# Security

## Reporting a vulnerability

Please report vulnerabilities privately through [GitHub security advisories](https://github.com/udondan/reminders-cli/security/advisories/new), not in a public issue.

## Scope

`reminders` reads and changes the reminders of the Mac it runs on through Apple's EventKit. It has no network code, sends nothing anywhere and stores no files, credentials or settings of its own. Its output goes to stdout and its errors to stderr.

On the first command that needs the store, it asks for full access to Reminders. macOS grants that access per app, to the app that launched the command (for example Terminal, iTerm or Visual Studio Code), not to the binary. Every other program started from that app can then read and change all reminders too. `reminders doctor` shows which app holds the access and never asks for it. `--help`, `--version` and `--generate-completion-script` do not ask for it either.

The tool runs with the rights of the user who starts it and needs no elevated rights.

`add`, `edit`, `postpone`, `complete`, `uncomplete`, `delete`, `new-list` and `delete-list` change data in Reminders, which syncs it to the accounts that hold the lists, like iCloud. A batch command resolves every ID first and changes nothing if one of them fails. `delete-list` only accepts a list ID or a full list name (ignoring case), never a part of a name, refuses the default list and read-only lists, and deletes nothing without `--confirm`.

Titles, notes and list names are printed as they are stored. Lists shared with you can hold text written by other people, so scripts and agents that read the output should treat it as data, not as instructions. When a shell completes list names, each name is escaped for that shell, so a list name like `$(...)` is never run.

The scripts in `.github/scripts/live-test/` are for GitHub Actions runners only and refuse to run anywhere else. `grant-reminders-access.sh` writes to the macOS permission database to skip the access prompt, which only works where System Integrity Protection is disabled. Never run it on your own Mac.
