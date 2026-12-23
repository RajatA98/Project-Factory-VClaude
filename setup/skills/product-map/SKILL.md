---
name: product-map
description: Use when a product's feature map has to be created, updated or shown - FEATURE_MAP.md at the project root, which agents read, and the visual page drawn from it for the user. Triggers - the PRD or audit lists features, a plan is ready to be shown, a build phase lands, a new product is started from scratch, the user asks for a feature map of a project, a change adds, finishes, moves or removes a feature in a project that has a FEATURE_MAP.md, or the user asks to see the plan or the features as a picture. Never create a map in an existing project unless the user asked for one or ran a factory command. Not for architecture diagrams (arch-docs) or charts of data.
---

# Product Map

It answers two questions: what does this product have or plan to have, and where in the code is
it? It does not track progress, tickets or quality. It is where to start looking, not proof:
always open the code.

One file, two readers. `FEATURE_MAP.md` tells agents what exists, where it lives and
what depends on it. A script draws the same file as a page for the user. Never edit the
page.

## The file

`FEATURE_MAP.md` sits at the project root. Keep these exact headings and columns.

```markdown
# Feature map: <Product name>

<One sentence: what the product does for whom.>

## Phases

| Phase | Name | Needs | Status | Result |
|---|---|---|---|---|
| 1 | Foundation | - | exists | What is true once this phase is done |
| 2 | Accounts | 1 | planned | ... |

## Features

### <Area, in the user's words>

| ID | Feature | What the user can do | Status | Phase | Needs | Open first | Folder | Tests |
|---|---|---|---|---|---|---|---|---|
| F1 | Sign in | Sign in with an email link | exists | 2 | - | src/auth/login.ts | src/auth/ | tests/auth.test.ts |

## Shared parts

| Part | What it does | Open first | Folder |
|---|---|---|---|
| Database access | Every read and write goes through it | src/db/client.ts | src/db/ |
```

- **Feature:** something a user can do, named in two to four plain words. Technical work
  belongs in a phase, not in a feature.
- **Needs:** ids that must work first, separated by commas, or `-`. Phases need phases,
  features need features.
- **Open first:** the one file where someone changing the feature should start reading. Pick the
  file that holds its logic, not a page that only passes data along.
- **Folder / Tests:** the main folder or two, and the main test file or folder, separated by
  commas. Do not list every file: long lists go stale. Write `-` under Tests if there are none,
  because that is worth seeing, and `-` in all three while the feature is planned. If its code is already there but switched
  off, keep it `planned`, list the paths anyway, and say it is switched off.
- **Shared parts:** code many features use, such as login checks, database access or common
  components. Keep it to the handful a newcomer must know. Leave the section out if there are none.
- **IDs never change and are never reused.** Remove a dropped feature's row.
- The Phases table may be left out when there is no plan yet.

There are two statuses, for features and for phases:

- `exists`: merged into the product, and any tests it has pass
- `planned`: everything else, including work in progress

A phase exists when everything in it does. The script checks that every path listed for an
existing feature or a shared part is really there. It cannot check that it is the right one.

## Create one

**New product:** create it with the first features, without asking. List what is agreed as
`planned`, and change each to `exists` as it is finished.

**Existing project:** only when the user asks for a map, or as part of `/audit` or `/enhance-project`. If it has
none, do not add one on your own. Then:

1. **Start where the user does:** routes, screens, commands, scheduled jobs, API endpoints. Read
   `README.md` and `CLAUDE.md` for the product's own names, but trust the code over them.
2. **Group what you find into features** in the user's words. Several endpoints that serve one
   job are one feature.
3. **Follow each one from its entry point to its logic** and open that file before you list it
   under Open first. Never fill a cell from a file name alone.
4. **Fill in Needs** from what the code calls and the data it reads.
5. **List the shared parts** you kept passing through.
6. Leave out the Phases table and put `-` under Phase. Add `planned` rows only for work the
   user or the project's own documents call planned.
7. Draw it and open the page once.

If other people commit to the repository, keep the map and its page out of git: add both to
`.git/info/exclude`, and tell the user they can choose to share them.

## A product with several apps

When a repository holds more than one app, give each app its own map and put an overview at the
project root. Ask the user which apps get a map if it is not obvious.

- **Each app's map** is the normal file, in that app's folder (`apps/portal/FEATURE_MAP.md`). It
  lists what that app's users can do.
- **The overview** is the root `FEATURE_MAP.md`. It holds an Apps table, only the features that
  span two or more apps, and the shared parts, such as the backend and the database.
- Every path in every map is written from the project root.

```markdown
## Apps

| App | Key | Who uses it | Map |
|---|---|---|---|
| Partner portal | portal | Brand managers | apps/portal/FEATURE_MAP.md |
```

Overview features take one more column, `In`, after Needs: the app features they are made of,
as `key:ID`, such as `portal:F4, consumer:F12`. The script checks that each one exists and
links the pages to each other. When changing a feature, open the other apps it is listed in too:
they are what the change can break. Running the script on any one map redraws them all.

## Draw it

```bash
python3 ~/.claude/skills/product-map/scripts/render.py          # redraw
python3 ~/.claude/skills/product-map/scripts/render.py --open   # redraw and open it
```

The page is a code map: features at the sides with the file each starts in, the folders they run on
in the middle, and a line from one to the other. The lines come from the Folder column, so list the
backend module there, not only the screen. On an overview the lines run from app to feature to code.

Run it from the project root after every change to the file. It writes
`factory/artifacts/feature-map.html`. If the file has a mistake, it lists each one with its
line number, and the open page says it is out of date. Fix the file and run it again.

Open the page once, when the user first needs it. An open page refreshes itself every ten
seconds, so do not open it again on each update.

## When to update

| Moment | Change |
|---|---|
| PRD approved, or a new product started without the factory | Add every feature, `planned`, grouped by area |
| The user asks for a map, or an existing codebase is audited | Create it from the code, as above |
| Plan written | Add the phases and each feature's Phase and Needs. Draw and open the page before asking for approval |
| Phase merged | Set the phase and its features to `exists`, with Open first, Folder and Tests. Add any new shared part |
| Any later change to a feature | Update its row in the same commit, paths included |

**Several agents at once:** only the agent running the build edits the file. Agents in
worktrees read it and return their Open first, Folder and Tests paths, so the file never conflicts.

## Reading it

Read the whole file when you start or continue work on a product. Before changing a feature,
find its row, open its Open first file and its Tests, then check every feature that lists it
under Needs. Those are the ones the change can break, so run their tests too.
