"""Run: python3 setup/tests/test_db_guard.py"""
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "db_guard.py")
SB = "mcp__claude_ai_Supabase__execute_sql"
BLOCK = [
    "drop table users", "DROP TABLE IF EXISTS public.users CASCADE", "alter table users drop column email",
    "alter table users drop email", "drop schema app cascade", "truncate users", "select 1; TRUNCATE TABLE a, b",
    "delete from users", 'DELETE FROM public."Users";', "delete from users where true", "delete from users where 1=1",
    "update users set plan='free'", "update users u set name = (select n from x where x.id = u.id)",
    "with d as (delete from a returning *) select * from d where id = 1", "do $$ begin delete from users; end $$",
    "delete from users -- where id = 1", "drop /* x */ table users",
]
ALLOW = [
    "select * from users", "create table a (id int references b(id) on delete cascade)", "alter table a add column c text",
    "delete from users where id = 1", "update users set plan='free' where id = 1", "drop policy p on users",
    "alter table a drop constraint c", "alter table a alter column b drop not null", "drop index if exists i",
    "insert into a values (1) on conflict (id) do update set n = 2", "insert into notes values ('drop table users')",
    "create policy p on users for delete using (true)", "select * from a for update",
    "create function f() returns void as $$ begin delete from tmp; end $$ language plpgsql",
    "create trigger t before update or delete on users for each row execute function f()",
]
bad = 0


def run(tool, args, cwd):
    p = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps({"tool_name": tool, "tool_input": args, "cwd": cwd}),
                       capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": cwd})
    assert p.returncode == 0, p.stderr
    return "deny" in p.stdout


def check(want, tool, args, cwd):
    global bad
    if run(tool, args, cwd) != want:
        bad += 1
        print("WRONG, should", "block" if want else "allow", args)


with tempfile.TemporaryDirectory() as d:
    os.mkdir(d + "/.claude")
    open(d + "/.claude/test-databases", "w").write("testref123  # made by the build\n")
    open(d + "/wipe.sql", "w").write("delete from users;")
    for q in BLOCK:
        check(True, SB, {"project_id": "live", "query": q}, d)
        check(False, SB, {"project_id": "testref123", "query": q}, d)
    for q in ALLOW:
        check(False, SB, {"project_id": "live", "query": q}, d)
    for c in ['psql "$DATABASE_URL" -c "drop table users"', "psql $URL -f wipe.sql", "psql $URL -c 'delete from users'"]:
        check(True, "Bash", {"command": c}, d)
    for c in ["psql postgres://localhost/x -c 'drop table users'", "git commit -m 'drop table users'",
              "psql $URL -c 'delete from users where id = 1'", "psql $URL -c 'select 1'"]:
        check(False, "Bash", {"command": c}, d)
print("PASS" if not bad else f"FAIL: {bad} wrong")
sys.exit(bool(bad))
