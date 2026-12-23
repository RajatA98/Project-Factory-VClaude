# Feature map: Toolshed (sample)

Neighbours lend tools to each other.

## Phases

| Phase | Name | Needs | Status | Result |
|---|---|---|---|---|
| 1 | Foundation | - | exists | The app runs online with a database and automated tests |
| 2 | Accounts | 1 | exists | People can join and set their neighbourhood |
| 3 | Tool listings | 2 | planned | People can list tools and find them |
| 4 | Messages | 2 | planned | Neighbours can talk to each other |
| 5 | Borrowing | 3, 4 | planned | A loan runs from request to return |
| 6 | Launch polish | 5 | planned | Ready for real users |

## Features

### Joining

| ID | Feature | What the user can do | Status | Phase | Needs | Open first | Folder | Tests |
|---|---|---|---|---|---|---|---|---|
| F1 | Sign in by email | Sign in with a link, no password | exists | 2 | - | src/auth/index.ts | src/auth/ | tests/auth.test.ts |
| F2 | Neighbourhood | Choose the area they live in | exists | 2 | F1 | src/profile/area.ts | src/profile/ | tests/area.test.ts |

### Finding tools

| ID | Feature | What the user can do | Status | Phase | Needs | Open first | Folder | Tests |
|---|---|---|---|---|---|---|---|---|
| F3 | List a tool | Add a tool with a photo | planned | 3 | F1 | - | - | - |
| F4 | Search nearby | Find tools close to home | planned | 3 | F2, F3 | - | - | - |

### Borrowing

| ID | Feature | What the user can do | Status | Phase | Needs | Open first | Folder | Tests |
|---|---|---|---|---|---|---|---|---|
| F5 | Message a neighbour | Ask about a tool | planned | 4 | F1 | - | - | - |
| F6 | Request a loan | Ask for a tool on set dates | planned | 5 | F3, F5 | - | - | - |
| F7 | Return reminder | Get a reminder the day before | planned | 5 | F6 | - | - | - |
| F8 | Rate a loan | Leave a rating after return | planned | 6 | F6 | - | - | - |

## Shared parts

| Part | What it does | Open first | Folder |
|---|---|---|---|
| Database access | Every read and write goes through it | src/db/client.ts | src/db/ |
