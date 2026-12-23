"""Run: python3 setup/tests/test_product_map.py"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.join(HERE, "..", "skills", "product-map", "scripts", "render.py")
GOOD = open(os.path.join(HERE, "fixtures", "sample-feature-map.md"), encoding="utf-8").read()
bad = []


def draw(text, old_page=""):
    with tempfile.TemporaryDirectory() as d:
        src, dst = d + "/FEATURE_MAP.md", d + "/out/map.html"
        open(src, "w", encoding="utf-8").write(text)
        for f in ("src/db/client.ts", "src/auth/index.ts", "src/profile/area.ts", "tests/auth.test.ts", "tests/area.test.ts"):
            os.makedirs(os.path.dirname(f"{d}/{f}"), exist_ok=True)
            open(f"{d}/{f}", "w").close()
        if old_page:
            os.makedirs(d + "/out")
            open(dst, "w", encoding="utf-8").write(old_page)
        p = subprocess.run([sys.executable, "-I", RENDER, src, dst], capture_output=True, text=True)
        return p.returncode, p.stderr, open(dst, encoding="utf-8").read() if os.path.exists(dst) else ""


def expect(name, ok):
    if not ok:
        bad.append(name)


code, err, page = draw(GOOD)
expect("good file draws", code == 0)
data = json.loads(re.search(r'<script id="data"[^>]*>(.*?)</script>', page, re.S).group(1))
expect("reads 6 phases and 8 features", (len(data["phases"]), len(data["features"])) == (6, 8))
expect("reads shared parts", [s["name"] for s in data["shared"]] == ["Database access"])
expect("reads dependencies", data["phases"][4]["needs"] == ["3", "4"])
_, _, page = draw(GOOD.replace("Sign in by email", "</script><script>alert(1)</script>"))
expect("text cannot break out of the page", "<script>alert(1)" not in page)
for name, old, new, says in (
    ("unknown status", "| planned | 6 |", "| finished | 6 |", "is not one of"),
    ("missing dependency", "| 6 | F6 |", "| 6 | F99 |", "F99, which does not exist"),
    ("circle", "| 1 | Foundation | - |", "| 1 | Foundation | 6 |", "in a circle"),
    ("repeated id", "| F2 |", "| F1 |", "used twice"),
    ("exists without a file to open", "| src/auth/index.ts |", "| - |", "exactly one file under Open first"),
    ("a folder to open first", "| src/auth/index.ts |", "| src/auth/ |", "name the file to open"),
    ("shared part that is not there", "| src/db/client.ts |", "| src/db/gone.ts |", "Database access points to src/db/gone.ts"),
    ("missing column", "| Open first | Folder | Tests |", "| Code | Folder | Tests |", "no column named open first"),
    ("code that is not there", "| src/auth/ |", "| src/gone/ |", "src/gone/, which is not there"),
    ("test that is not there", "| tests/auth.test.ts |", "| tests/gone.ts |", "tests/gone.ts, which is not there"),
    ("phase ahead of its features", "| 3 | Tool listings | 2 | planned |", "| 3 | Tool listings | 2 | exists |", "but its phase says it exists"),
    ("broken row", "| F7 | Return reminder |", "| F7 |", "columns"),
):
    expect(name + " (test text found)", old in GOOD)
    code, err, page = draw(GOOD.replace(old, new, 1))
    expect(name, code != 0 and says in err and not page)
good_page = draw(GOOD)[2]
_, _, page = draw(GOOD.replace("| src/auth/ |", "| src/gone/ |"), good_page)
expect("an old page says it is out of date", "out of date: FEATURE_MAP.md has 1 mistake to fix" in page)
# An overview with two app maps
with tempfile.TemporaryDirectory() as d:
    cols = "| ID | Feature | What the user can do | Status | Phase | Needs | Open first | Folder | Tests |\n" + "|---" * 9 + "|\n"
    app = "# Feature map: {0}\n\n## Features\n\n" + cols + "| F1 | {0} pay | Pays | exists | - | - | {1}/pay.ts | {1}/ | - |\n"
    top = ("# Feature map: Shop\n\n## Apps\n\n| App | Key | Who uses it | Map |\n|---|---|---|---|\n| Phone | phone | Buyers | a/FEATURE_MAP.md |\n"
           "| Web | web | Sellers | b/FEATURE_MAP.md |\n\n## Features\n\n" + cols.replace("| Needs |", "| Needs | In |").replace("|---" * 9, "|---" * 10)
           + "| X1 | Payment | Money moves | exists | - | - | phone:F1, web:F1 | a/pay.ts | a/ | - |\n")
    for folder, name in (("a", "Phone"), ("b", "Web")):
        os.mkdir(f"{d}/{folder}")
        open(f"{d}/{folder}/pay.ts", "w").close()
        open(f"{d}/{folder}/FEATURE_MAP.md", "w").write(app.format(name, folder))
    open(d + "/FEATURE_MAP.md", "w").write(top)
    run = lambda *a: subprocess.run([sys.executable, "-I", RENDER, *a], capture_output=True, text=True, cwd=d)
    p = run("a/FEATURE_MAP.md")
    out = d + "/factory/artifacts/feature-map"
    expect("one app map redraws them all", p.returncode == 0 and all(os.path.exists(out + x) for x in (".html", "-phone.html", "-web.html")))
    get = lambda x: json.loads(re.search(r'<script id="data"[^>]*>(.*?)</script>', open(out + x).read(), re.S).group(1))
    if p.returncode == 0:
        expect("overview links to app features", [i["href"] for i in get(".html")["features"][0]["in"]] == ["feature-map-phone.html#fF1", "feature-map-web.html#fF1"])
        expect("app features link back", get("-web.html")["features"][0]["partOf"][0]["href"] == "feature-map.html#fX1")
    open(d + "/FEATURE_MAP.md", "w").write(top.replace("web:F1", "web:F9"))
    p = run()
    expect("link to a feature that is not there", p.returncode != 0 and "web:F9, which is not in any app map" in p.stderr)
    expect("app pages say they are out of date too", 'id="old">This page is out of date' in open(out + "-web.html").read())
print("PASS" if not bad else "FAIL: " + "; ".join(bad))
sys.exit(bool(bad))
