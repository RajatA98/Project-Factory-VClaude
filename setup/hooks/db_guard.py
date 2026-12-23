#!/usr/bin/env python3
"""Stops database commands that would wipe real data. Everything else runs with no prompt.

A Claude Code PreToolUse hook for Supabase tools and for psql / supabase commands in Bash.
Blocked: dropping a table, column, schema or database; TRUNCATE; DELETE or UPDATE with no
real WHERE. Allowed anyway on a local database, or on a database whose id is listed (one
per line) in the project's .claude/test-databases file.
It reads the text of a command, so it is a safety net and not a wall. Keep backups on.
"""
import json, os, re, sys

NAME = r'(?:"[^"]+"|[\w$]+)(?:\s*\.\s*(?:"[^"]+"|[\w$]+))*'


def clean(sql):
    """Remove comments, text values, and function bodies (stored, not run)."""
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)

    def body(m):
        runs_now = re.search(r"\bdo\s*(language\s+\w+\s*)?$", sql[: m.start()], re.I)
        return " " + m.group(2) + " " if runs_now else " '' "

    sql = re.sub(r"(\$\w*\$)(.*?)\1", body, sql, flags=re.S)
    return re.sub(r"'(?:[^']|'')*'", "''", sql)


def rest_of_statement(text):
    """Text up to the end of this statement or the bracket that closes it."""
    depth = 0
    for i, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return text[:i]
        elif ch == ";" and depth == 0:
            return text[:i]
    return text


def has_real_where(text):
    flat = text
    while re.search(r"\([^()]*\)", flat):  # a WHERE inside brackets belongs to something else
        flat = re.sub(r"\([^()]*\)", " x ", flat)
    m = re.search(r"\bwhere\b(.*)", flat, re.I | re.S)
    return bool(m) and not re.match(r"\s*(true|1\s*=\s*1|''\s*=\s*'')\s*(returning\b.*)?$", m.group(1), re.I | re.S)


def problem(sql):
    s = clean(sql)
    m = re.search(r"\bdrop\s+(table|schema|database|column)\b", s, re.I)
    if m:
        return f"it drops a {m.group(1).lower()}"
    if re.search(r"\balter\s+table\b[^;]*\bdrop\s+(?!constraint\b|default\b|not\b|expression\b|identity\b)", s, re.I):
        return "it drops a column"
    if re.search(r"(^|;|\bbegin\b|\bthen\b)\s*truncate\b", s, re.I):
        return "it empties a table"
    for word, pattern in (
        ("deletes", r"\bdelete\s+from\s+(?:only\s+)?" + NAME),
        ("updates", r"\bupdate\s+(?:only\s+)?(?!set\b)" + NAME + r"(?:\s+(?:as\s+)?(?!set\b)\w+)?\s+set\b"),
    ):
        for m in re.finditer(pattern, s, re.I):
            if not has_real_where(rest_of_statement(s[m.end():])):
                return f"it {word} every row in a table"
    return None


def test_databases(root):
    try:
        with open(os.path.join(root, ".claude", "test-databases"), encoding="utf-8") as f:
            return {line.split("#")[0].strip() for line in f} - {""}
    except OSError:
        return set()


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    tool, args = event.get("tool_name", ""), event.get("tool_input") or {}
    cwd = event.get("cwd") or os.getcwd()
    safe = test_databases(os.environ.get("CLAUDE_PROJECT_DIR") or cwd)
    if tool == "Bash":
        cmd = args.get("command", "")
        if not re.search(r"(^|[\s;&|(/])psql\b|\bsupabase\s+db\b", cmd):
            return
        if re.search(r"localhost|127\.0\.0\.1|--local\b", cmd) or any(i in cmd for i in safe):
            return
        sql = cmd
        for path in re.findall(r"(?:-f|--file|<)[\s=]*([^\s;&|<>]+)", cmd):
            try:
                with open(os.path.join(cwd, path.strip("\"'")), encoding="utf-8") as f:
                    sql += ";\n" + f.read()
            except OSError:
                pass
        # Inside a shell command the quotes belong to the shell, not to SQL.
        sql = re.sub(r"[\"']", " ; ", cmd) + sql[len(cmd):]
    else:
        if args.get("project_id") in safe:
            return
        sql = args.get("query") or ""
    why = problem(sql)
    if why:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"Blocked by db_guard: {why}, and this database may hold real data. Do not look for another "
                "way to run it. Use a safer change (add instead of drop, rename instead of delete, a WHERE that "
                "names the rows) or a Supabase branch or local database. If the data really must go, give the "
                "user the exact SQL to run themselves."),
        }}))


main()
