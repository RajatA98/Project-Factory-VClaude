#!/usr/bin/env python3
"""Draws FEATURE_MAP.md as a page. Usage: render.py [--open] [FEATURE_MAP.md] [output.html]
An overview map with an Apps table also draws the map of each app it lists.
Checks the file first and lists every problem with its line number. Standard library only."""
import datetime, json, os, re, subprocess, sys

STATUSES = ["exists", "planned"]


def cells(line):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def ids(text):
    return [x for x in re.split(r"[,\s]+", text or "") if x and x not in "-–—"]


def paths(text):
    return [x.strip().strip("`") for x in (text or "").split(",") if x.strip() and x.strip() not in "-–—"]


COLUMNS = {
    "apps": ["app", "key", "who uses it", "map"],
    "phases": ["phase", "name", "needs", "status", "result"],
    "features": ["id", "feature", "what the user can do", "status", "phase", "needs", "open first", "folder", "tests"],
    "shared parts": ["part", "what it does", "open first", "folder"],
}


def parse(text):
    out, bad = {"title": "Feature map", "about": "", "phases": [], "features": [], "shared": [], "apps": []}, []
    section = area = head = None
    for n, line in enumerate(re.sub(r"<!--.*?-->", lambda m: "\n" * m.group().count("\n"), text, flags=re.S).split("\n"), 1):
        if line.startswith("# "):
            out["title"] = re.sub(r"^feature map:\s*", "", line[2:].strip(), flags=re.I)
        elif line.startswith("## "):
            section, area, head = line[3:].strip().lower(), None, None
        elif line.startswith("### "):
            area, head = line[4:].strip(), None
        elif line.lstrip().startswith("|"):
            row = cells(line)
            if all(re.fullmatch(r":?-+:?", c) for c in row):
                continue
            if head is None:
                head = [c.lower() for c in row]
                missing = [c for c in COLUMNS.get(section, []) if c not in head]
                if missing:
                    bad.append(f"line {n}: the table has no column named {', '.join(missing)}")
                continue
            if len(row) != len(head):
                bad.append(f"line {n}: {len(row)} cells, but the table has {len(head)} columns")
                continue
            r = dict(zip(head, row))
            item = {"line": n, "status": r.get("status", "").lower(), "needs": ids(r.get("needs"))}
            if section == "phases":
                item.update(id=r.get("phase", ""), name=r.get("name", ""), text=r.get("result", ""))
                out["phases"].append(item)
            elif section == "features":
                item.update(id=r.get("id", ""), name=r.get("feature", ""), text=r.get("what the user can do", ""),
                            phase=r.get("phase", "").strip("-"), start=paths(r.get("open first")),
                            folder=paths(r.get("folder")), tests=paths(r.get("tests")), area=area or "Features", **{"in": ids(r.get("in"))})
                out["features"].append(item)
            elif section == "apps":
                out["apps"].append({"line": n, "name": r.get("app", ""), "key": r.get("key", ""),
                                    "text": r.get("who uses it", ""), "map": r.get("map", "").strip("`")})
            elif section == "shared parts":
                out["shared"].append({"line": n, "name": r.get("part", ""), "text": r.get("what it does", ""),
                                      "start": paths(r.get("open first")), "folder": paths(r.get("folder"))})
        elif line.strip() and section is None and not out["about"]:
            out["about"] = line.strip()
    return out, bad


def check_paths(x, name, root, bad):
    if len(x["start"]) != 1:
        bad.append(f"line {x['line']}: {name} needs exactly one file under Open first")
    for p in x["start"] + x["folder"] + x.get("tests", []):
        if not os.path.exists(os.path.join(root, p)):
            bad.append(f"line {x['line']}: {name} points to {p}, which is not there")
        elif p in x["start"] and not os.path.isfile(os.path.join(root, p)):
            bad.append(f"line {x['line']}: {name} has the folder {p} under Open first; name the file to open")


def check(m, bad, root):
    for kind in ("phases", "features"):
        seen = {}
        for i in m[kind]:
            where = f"line {i['line']}:"
            if not i["id"] or not i["name"]:
                bad.append(f"{where} needs an id and a name")
            if i["id"] in seen:
                bad.append(f"{where} {i['id']} is used twice")
            seen[i["id"]] = i
            if i["status"] not in STATUSES:
                bad.append(f"{where} status '{i['status']}' is not one of {', '.join(STATUSES)}")
        for i in m[kind]:
            for x in i["needs"]:
                if x not in seen:
                    bad.append(f"line {i['line']}: needs {x}, which does not exist")
        # Peel off whatever has all its needs met; anything left is in a circle.
        left = dict(seen)
        while True:
            free = [k for k, v in left.items() if not any(x in left for x in v["needs"])]
            if not free:
                break
            for k in free:
                del left[k]
        if left:
            bad.append(f"{kind} that need each other in a circle: {', '.join(left)}")
    phases = {p["id"]: p for p in m["phases"]}
    for f in m["features"]:
        if f["phase"] and f["phase"] not in phases:
            bad.append(f"line {f['line']}: phase {f['phase']} does not exist")
        elif f["phase"] and phases[f["phase"]]["status"] == "exists" and f["status"] == "planned":
            bad.append(f"line {f['line']}: {f['id']} is planned, but its phase says it exists")
        if f["status"] == "exists" or f["start"] or f["folder"]:
            check_paths(f, f["id"], root, bad)
        for p in f["folder"]:
            if os.path.isdir(os.path.join(root, p)) and not p.endswith("/"):
                f["folder"][f["folder"].index(p)] = p + "/"
    for s in m["shared"]:
        check_paths(s, s["name"] or "this part", root, bad)
    return bad


def mark_old(dst, n):
    """Tell anyone looking at the last good page that it is out of date."""
    if os.path.exists(dst):
        page = open(dst, encoding="utf-8").read()
        note = f"This page is out of date: FEATURE_MAP.md has {n} mistake{'s' if n > 1 else ''} to fix."
        page = re.sub(r'<p class="old" id="old"[^>]*>.*?</p>', f'<p class="old" id="old">{note}</p>', page, count=1)
        open(dst, "w", encoding="utf-8").write(page)


def read(path):
    try:
        return open(path, encoding="utf-8").read()
    except OSError:
        return None


def overview_of(src):
    """The overview that lists this map, or the map itself."""
    folder = os.path.dirname(src)
    while os.path.dirname(folder) != folder:
        folder = os.path.dirname(folder)
        text = read(os.path.join(folder, "FEATURE_MAP.md"))
        if text and any(os.path.realpath(os.path.join(folder, a["map"])) == os.path.realpath(src) for a in parse(text)[0]["apps"]):
            return os.path.join(folder, "FEATURE_MAP.md")
    return src


def link(top, kids, names):
    """Join the overview's features to the app features they are made of, in both directions."""
    bad = []
    for f in top["features"]:
        joined = []
        for ref in f["in"]:
            key, _, fid = ref.partition(":")
            hit = next((x for x in kids[key]["features"] if x["id"] == fid), None) if key in kids else None
            if not hit:
                bad.append(f"line {f['line']}: {f['id']} lists {ref}, which is not in any app map")
                continue
            joined.append({"app": key, "name": f"{names[key][0]}: {hit['name']}", "href": f"{names[key][1]}#f{fid}"})
            hit.setdefault("partOf", []).append({"name": f["name"], "href": f"{names[''][1]}#f{f['id']}"})
        f["in"] = joined
    return bad


def main():
    args = [a for a in sys.argv[1:] if a != "--open"]
    asked = os.path.abspath(args[0] if args else "FEATURE_MAP.md")
    if read(asked) is None:
        sys.exit(f"{asked} not found")
    src = overview_of(asked)
    root = os.path.dirname(src)
    dst = os.path.abspath(args[1]) if len(args) > 1 else os.path.join(root, "factory", "artifacts", "feature-map.html")
    top, bad = parse(read(src))
    maps, outs, names = {"": top}, {"": dst}, {"": ("Overview", os.path.basename(dst))}
    for a in top["apps"]:
        text = read(os.path.join(root, a["map"]))
        if not re.fullmatch(r"[a-z0-9-]+", a["key"]) or a["key"] in maps:
            bad.append(f"line {a['line']}: {a['name']} needs its own key, in lowercase letters")
        elif text is None:
            bad.append(f"line {a['line']}: {a['name']} points to {a['map']}, which is not there")
        else:
            maps[a["key"]], more = parse(text)
            outs[a["key"]] = f"{os.path.splitext(dst)[0]}-{a['key']}.html"
            names[a["key"]] = (a["name"], os.path.basename(outs[a["key"]]))
            bad += [f"{a['map']} {b}" for b in more]
    for key, m in maps.items():
        found = []
        if not m["features"] and not m["phases"] and not m["apps"]:
            found.append("no phases and no features found")
        check(m, found, root)
        where = next((a["map"] + " " for a in top["apps"] if a["key"] == key), "")
        bad += [where + b for b in found]
    bad += link(top, {k: v for k, v in maps.items() if k}, names)
    if bad:
        for out in outs.values():
            mark_old(out, len(bad))
        sys.exit("FEATURE_MAP.md needs fixing, so the page still shows the last good version:\n  " + "\n  ".join(bad))
    for a in top["apps"]:
        fs = maps[a["key"]]["features"]
        a.update(href=names[a["key"]][1], exists=sum(f["status"] == "exists" for f in fs), total=len(fs))
    template = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html"), encoding="utf-8").read()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for key, m in maps.items():
        m["drawn"] = datetime.datetime.now().strftime("%d %b, %H:%M:%S")
        m["base"] = next((os.path.dirname(a["map"]) for a in top["apps"] if a["key"] == key), "")
        m["nav"] = [{"name": n, "href": h, "here": k == key} for k, (n, h) in names.items()] if len(maps) > 1 else []
        data = json.dumps(m, ensure_ascii=False).replace("<", "\\u003c")
        title = m["title"].replace("&", "&amp;").replace("<", "&lt;")
        with open(outs[key] + ".tmp", "w", encoding="utf-8") as f:
            f.write(template.replace("__TITLE__", title).replace("__DATA__", data))
        os.replace(outs[key] + ".tmp", outs[key])  # an open page never reloads a half-written file
        done = sum(f["status"] == "exists" for f in m["features"])
        print(f"drew {outs[key]}: {done} of {len(m['features'])} features exist, {len(m['phases'])} phases")
    if "--open" in sys.argv:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", dst], check=False)


main()
