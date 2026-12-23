#!/usr/bin/env bash
# Checks that the Claude Code setup matches what this repo describes.
# Usage: bash setup/check.sh            (run every check)
#        bash setup/check.sh name ...   (run only the named checks)
# Prints PASS/FAIL per check and exits non-zero if any check fails.

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLAUDE_HOME="$HOME/.claude"
SETTINGS="$CLAUDE_HOME/settings.json"
FAILED=0

pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; FAILED=1; }

# Read a value out of settings.json with python (standard library only).
settings_py() { python3 -I -c "import json,sys; d=json.load(open('$SETTINGS')); $1"; }

check_settings_parses() {
  if settings_py "pass" 2>/dev/null; then pass settings_parses
  else fail settings_parses "$SETTINGS is not valid JSON"; fi
}

check_no_old_projects() {
  local hits
  hits=$(grep -rIil -E "medbridge|nerdy|alert_clinician|patient_id" \
    "$REPO/.claude/commands" "$REPO/.claude/CLAUDE.md" "$REPO/setup" \
    "$CLAUDE_HOME/commands" "$CLAUDE_HOME/CLAUDE.md" \
    "$HOME"/.agents/skills/source-command-* \
    "$HOME/.codex/prompts" "$HOME/.codex/skills" 2>/dev/null \
    | grep -v -E "/\.system/|setup/REMOVED\.md$|setup/check\.sh$")
  if [ -z "$hits" ]; then pass no_old_projects
  else fail no_old_projects "old project content in: $(echo "$hits" | tr '\n' ' ')"; fi
}

check_design_two_only() {
  local bad=""
  for s in high-end-visual-design minimalist-ui industrial-brutalist-ui redesign-existing-projects; do
    [ -e "$CLAUDE_HOME/skills/$s" ] && bad="$bad $s"
  done
  # The build job belongs to Anthropic's frontend-design plugin. The older
  # Taste skill must be absent or switched off so the two do not compete.
  local fd taste
  fd=$(settings_py "print(d.get('enabledPlugins',{}).get('frontend-design@claude-plugins-official'))")
  [ "$fd" = "True" ] || bad="$bad frontend-design-plugin-off"
  taste=$(settings_py "print(d.get('skillOverrides',{}).get('design-taste-frontend'))")
  [ -e "$CLAUDE_HOME/skills/design-taste-frontend" ] && [ "$taste" != "off" ] && bad="$bad design-taste-frontend-still-on"
  if [ -z "$bad" ]; then pass design_two_only
  else fail design_two_only "problem:$bad"; fi
}

# Plugins that should be switched on everywhere. Tool plugins are per project.
GLOBAL_PLUGINS="claude-council@hex-plugins code-review@claude-plugins-official frontend-design@claude-plugins-official github@claude-plugins-official playwright@claude-plugins-official skill-creator@claude-plugins-official superpowers@claude-plugins-official"

check_global_plugins() {
  local on
  on=$(settings_py "print(' '.join(sorted(k for k,v in d.get('enabledPlugins',{}).items() if v)))")
  if [ "$on" = "$GLOBAL_PLUGINS" ]; then pass global_plugins
  else fail global_plugins "switched on: $on"; fi
}

check_links_ok() {
  local bad="" n=0 src dst
  while IFS=$'\t' read -r src dst; do
    n=$((n+1))
    if [ ! -L "$CLAUDE_HOME/$dst" ]; then bad="$bad $dst(not-a-link)"
    elif [ "$(readlink "$CLAUDE_HOME/$dst")" != "$REPO/$src" ]; then bad="$bad $dst(points-elsewhere)"
    elif [ ! -e "$CLAUDE_HOME/$dst" ]; then bad="$bad $dst(broken)"
    fi
  done < <(bash "$REPO/setup/install.sh" --list)
  if [ "$n" -eq 0 ]; then fail links_ok "install.sh lists no links"
  elif [ -z "$bad" ]; then pass "links_ok ($n links)"
  else fail links_ok "fix with: bash setup/install.sh  --$bad"; fi
}

check_global_rules() {
  local f="$CLAUDE_HOME/CLAUDE.md" missing=""
  for s in "Which skill for which job" "frontend-design" "impeccable" "app-speed" "Never invent a number"; do
    grep -qF "$s" "$f" || missing="$missing [$s]"
  done
  grep -qF "use the frontend design skill" "$f" && missing="$missing [old vague design line still present]"
  if [ -z "$missing" ]; then pass global_rules
  else fail global_rules "missing:$missing"; fi
}

check_added_skills() {
  local missing="" s
  # Every skill named in the "which skill for which job" table must be installed.
  for s in $(sed -n '/^## Which skill/,/^## Facts/p' "$REPO/setup/CLAUDE.md" | grep '^|' | grep -oE '`[a-z0-9-]+`' | tr -d '`' | sort -u); do
    # A skill counts as installed if it is in the skills folder or comes with a plugin.
    [ -f "$CLAUDE_HOME/skills/$s/SKILL.md" ] || ls "$CLAUDE_HOME"/plugins/cache/*/*/*/skills/"$s"/SKILL.md >/dev/null 2>&1 || missing="$missing $s"
  done
  if [ -z "$missing" ]; then pass added_skills
  else fail added_skills "named in the rules but not installed:$missing"; fi
}

check_design_hooks_global() {
  local n
  n=$(settings_py "h=d.get('hooks',{}); print(sum('impeccable' in x.get('command','') for ev in ('PostToolUse','Stop') for g in h.get(ev,[]) for x in g.get('hooks',[])))" 2>/dev/null)
  if [ "$n" = "2" ]; then pass design_hooks_global
  else fail design_hooks_global "expected the impeccable check in PostToolUse and Stop in $SETTINGS, found ${n:-0}"; fi
}

check_factory_habits() {
  local c="$REPO/.claude/commands" missing=""
  need() { grep -qF -- "$2" "$c/$1" || missing="$missing [$1: $2]"; }
  need decide.md "DESIGN.md";            need decide.md "Tool plugins"
  need plan.md "**Skill:**";             need plan.md "Screenshot checked"
  need implement.md 'read `DESIGN.md` first'; need implement.md "HANDOFF.md"
  need review.md "Most efficient approach"; need review.md "Run and assess the tests"
  need review.md "Regressions";          need review.md "Tests still needed"
  need polish-ui.md "impeccable";        need polish-ui.md "web-design-guidelines"
  need start-project.md '`Skill:` line'; need enhance-project.md '`Skill:` line'; need build.md '`Skill:` line'
  need start-project.md 'load `/build`'; need enhance-project.md 'load `/build`'; need ship.md "Checked commit"; need build.md "Create the build branch"; need build.md "Set up the services"; need plan.md "Setup list"
  local f; for f in prd audit enhance-project plan build; do need $f.md "FEATURE_MAP.md"; need $f.md "product-map"; done
  need implement.md "systematic-debugging"; need start-project.md "Flow and habits"
  need enhance-project.md "Flow and habits"; need understand.md "Superpowers"; need plan.md "Superpowers"
  # Motion rules are set in Decide and never during a build.
  need decide.md "motion-direction"; need start-project.md "motion-direction"; need enhance-project.md "motion-direction"
  grep -q "motion-direction" "$c/implement.md" && missing="$missing [implement.md must not load motion-direction]"
  # Strangers use these commands without my skills, so every mention of one
  # of my skills must be conditional ("if the ... skill is installed").
  local unconditional
  unconditional=$(grep -n -E "[Ss]uperpowers|impeccable|motion-direction|product-map|frontend-design|design-taste-frontend|app-speed|deep-research\` skill" "$c"/*.md | grep -v -E "[Ii]f .*installed" | cut -c1-120)
  [ -n "$unconditional" ] && missing="$missing [unconditional skill mention: $unconditional]"
  if [ -z "$missing" ]; then pass factory_habits
  else fail factory_habits "$missing"; fi
}

# The build steps live in build.md only, and security is the last check on the code.
check_build_order() {
  local c="$REPO/.claude/commands" order bad=""
  order=$(grep -oE '^### Step [0-9]+: (Debug|Review|Security|Ship|Report)' "$c/build.md" | sed 's/.*: //' | tr '\n' ' ')
  [ "$order" = "Debug Review Security Ship Report " ] || bad="$bad [order is: $order]"
  grep -lE '^#+ .*(Stop conditions|stop conditions|Security check|Debug check|merge contract)' "$c/start-project.md" "$c/enhance-project.md" >/dev/null && bad="$bad [build steps copied back into an orchestrator]"
  [ -e "$c/test-qa.md" ] && bad="$bad [test-qa.md is back; /review covers it]"
  if [ -z "$bad" ]; then pass build_order; else fail build_order "$bad"; fi
}

# The commands that are hard to undo must stay blocked in the live settings.
check_deny_rules() {
  local missing
  missing=$(python3 -I -c "
import json
w=json.load(open('$REPO/setup/settings.example.json'))['permissions']['deny']
h=json.load(open('$SETTINGS')).get('permissions',{}).get('deny',[])
print(' '.join('['+r+']' for r in w if r not in h))")
  if [ -z "$missing" ]; then pass deny_rules; else fail deny_rules "missing from $SETTINGS: $missing"; fi
}

check_db_guard() {
  local on
  on=$(settings_py "print(any('db_guard.py' in x.get('command','') and 'upabase' in g.get('matcher','') for g in d.get('hooks',{}).get('PreToolUse',[]) for x in g.get('hooks',[])))")
  if [ "$on" != "True" ]; then fail db_guard "not switched on in $SETTINGS"
  elif ! python3 "$REPO/setup/tests/test_db_guard.py" >/dev/null; then fail db_guard "run: python3 setup/tests/test_db_guard.py"
  else pass db_guard; fi
}

check_product_map() {
  if python3 "$REPO/setup/tests/test_product_map.py" >/dev/null 2>&1; then pass product_map
  else fail product_map "run: python3 setup/tests/test_product_map.py"; fi
}

check_one_code_reviewer() {
  local v; v=$(settings_py "print(d.get('skillOverrides',{}).get('code-review'))")
  if [ ! -e "$CLAUDE_HOME/skills/code-review" ] || [ "$v" = "off" ]; then pass one_code_reviewer
  else fail one_code_reviewer "the third-party code-review skill is on and competes with /review and the plugin"; fi
}

check_codex_fresh() {
  local bad="" f name body n
  for f in "$REPO"/.claude/commands/*.md; do
    name="$(basename "$f" .md)"
    # The command's body is everything after its frontmatter block.
    body="$(awk 'c>=2{print} /^---$/{c++}' "$f")"
    for t in "$HOME/.codex/prompts/$name.md" "$HOME/.codex/skills/$name/SKILL.md" "$HOME/.agents/skills/source-command-$name/SKILL.md"; do
      if [ ! -f "$t" ]; then bad="$bad missing:${t#$HOME/}"
      else
        # The copy must end with the whole command body, not just its last lines.
        n=$(printf '%s\n' "$body" | wc -l)
        [ "$(tail -n "$n" "$t")" = "$body" ] || bad="$bad stale:${t#$HOME/}"
      fi
    done
  done
  [ -e "$HOME/.codex/prompts/teach-implement.md" ] || [ -e "$HOME/.codex/skills/teach-implement" ] && bad="$bad teach-implement-still-present"
  for t in "$HOME/.codex/prompts/test-qa.md" "$HOME/.codex/skills/test-qa" "$HOME/.agents/skills/source-command-test-qa"; do [ -e "$t" ] && bad="$bad retired:${t#$HOME/}"; done
  if [ -z "$bad" ]; then pass codex_fresh
  else fail codex_fresh "fix with: bash setup/sync-codex.sh  --$(echo "$bad" | cut -c1-300)"; fi
}

check_no_private() {
  local hits
  hits=$( { git -C "$REPO" ls-files; git -C "$REPO" ls-files --others --exclude-standard; } | sort -u \
    | grep -v -E "^setup/REMOVED\.md$|^setup/check\.sh$|^\.gitignore$" \
    | while read -r f; do [ -f "$REPO/$f" ] && grep -IliE "/Users/[a-z]|cloudcred|gauntlet|cc-org|obsidian_vault|sk-ant-|credentials\.json" "$REPO/$f"; done )
  local ign=""
  git -C "$REPO" check-ignore -q .claude/council-cache || ign=" [.claude/council-cache is not ignored]"
  git -C "$REPO" check-ignore -q .claude/settings.local.json || ign="$ign [.claude/settings.local.json is not ignored]"
  if [ -z "$hits" ] && [ -z "$ign" ]; then pass no_private
  else fail no_private "$(echo $hits | cut -c1-300)$ign"; fi
}

ALL_CHECKS="settings_parses no_old_projects design_two_only global_plugins links_ok global_rules factory_habits build_order deny_rules db_guard product_map one_code_reviewer codex_fresh no_private added_skills design_hooks_global"

for name in ${@:-$ALL_CHECKS}; do
  if declare -F "check_$name" >/dev/null; then "check_$name"
  else fail "$name" "no such check"; fi
done
exit $FAILED
