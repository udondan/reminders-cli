# Contributing

## Setup

You need macOS 14 or later with a recent Xcode, plus:

- [mise](https://mise.jdx.dev), which runs the tasks (`mise tasks` lists them). `mise install` installs the versions of `mise.toml` that CI uses (actionlint, lychee, shellcheck, swiftlint).
- [qlty](https://docs.qlty.sh/cli/quickstart), which installs its linters itself.
- [jq](https://jqlang.org/download/).

Then install the git hooks once:

```sh
mise run hooks
```

This links every script of `.githooks` into the hooks directory shared by all worktrees. The hooks check locally what CI checks, so never skip them with `--no-verify`:

- `pre-commit` runs `swiftlint lint --strict`, the jq syntax check of the JSON files, `.github/scripts/check-skill-json-fields.sh`, `qlty check --all` and the qlty smells gate (fails on code smells that are new compared to `origin/main`). When the commit changes `.github/` or `mise.toml`, it also runs `actionlint` with shellcheck. zizmor is not run on its own: qlty runs it as a plugin.
- `pre-push` runs `lychee` over the README, `AGENTS.md` and the skill docs. It needs the network, so it is not part of the commit.

Build and test:

```sh
swift build -Xswiftc -warnings-as-errors
mise run test
```

Both library targets build with `-warnings-as-errors` (set in `Package.swift`), and CI passes the flag again, so a warning fails the build.

Other commands:

- `swift run reminders <subcommand> ...` runs the CLI without installing it.
- `mise run build-release` builds the universal arm64/x86_64 binary.
- `mise run package` builds the release tarball as published on GitHub.
- `mise run clean` removes build output.

## Tests

`mise run test` runs the unit tests (`swift test -Xswiftc -warnings-as-errors`). Run a single test with a filter of the form `<Target>.<TestCase>/<testMethod>`, where the method is optional:

```sh
swift test --filter RemindersTests.NaturalLanguageTests/testTomorrow
```

The unit tests never ask for Reminders access and never save to the store. They work on unsaved in-memory reminders, which is why the logic of a command lives in functions free of the EventKit store (`ReminderChanges.swift`, `ReminderFilter.swift`, `Resolution.swift` and others), and the methods of `Reminders` only fetch and save. Put new logic in such functions and test it there.

The code that needs the real store (the methods of `Reminders` and the `run()` of each subcommand) is tested by the live test in CI. `.github/scripts/live-test/live-test.sh` runs the built binary on a GitHub Actions runner against a throwaway list, with access granted by `.github/scripts/live-test/grant-reminders-access.sh`. Both scripts refuse to run outside GitHub Actions. Never run the grant script on your own Mac: it writes to the macOS permission database to skip the access prompt. To cover new store code, extend `live-test.sh` on its throwaway lists.

Codecov merges the coverage of the unit tests and of the live test. At least 80% of the lines a pull request changes must be covered, and the coverage of the whole project may drop by at most 1% against main. `swift test --enable-code-coverage` measures the unit tests locally; the store code is only covered in CI.

## Checking a change by hand

Run your build against a list made for that, never against lists you care about:

```sh
swift run reminders new-list "reminders-cli test"
swift run reminders add "reminders-cli test" Something to test
swift run reminders show "reminders-cli test" --format json
swift run reminders delete-list "reminders-cli test" --confirm
```

The first command asks for Reminders access for the app you run it from. `swift run reminders doctor` shows which app that is.

## Lint

CI runs all linters, all blocking. The git hooks (see Setup) run the fast ones on every commit and the link check on every push. To run them by hand:

```sh
qlty check --all
qlty smells --all
swiftlint lint --strict
lychee --config lychee.toml README.md AGENTS.md 'skills/**/*.md'
actionlint
git ls-files -z '*.json' '*.resolved' | xargs -0 -n1 jq empty
```

`qlty check` runs the plugins of `.qlty/qlty.toml`: SwiftLint (`.swiftlint.yml`), shellcheck, shfmt, yamllint (`.yamllint.yml`), markdownlint (`.markdownlint.yaml`), the workflow checks, secret scanners and a check for `TODO`/`NOTE`/`FIXME` comments. qlty's SwiftLint plugin only runs on macOS, so CI runs `swiftlint lint --strict` in its own job; qlty's actionlint runs without shellcheck, so CI also runs `actionlint` in its own job. `qlty check --all --filter <plugin>` runs one of them, and `qlty fmt --all` reformats the shell scripts (shfmt, with tabs). The zsh completion script is not checked: shfmt has no zsh dialect. On a pull request, CI fails on code smells (complexity, duplication) that are new compared to main.

Fix a finding instead of disabling its rule. A rule is only disabled or tuned in the linter's config where it conflicts with a deliberate pattern of the project, with the reason next to it. A single exception is a `// swiftlint:disable:next <rule>` with a comment saying why. Split code that trips a smell instead of suppressing it. A qlty finding that is intended is ignored in `.qlty/qlty.toml` with a `[[triage]]` entry narrowed to the rule and file, with the reason next to it.

A `TODO` or `NOTE` comment for open work needs a GitHub issue. Reference it in the comment (`// TODO(#124): ...`) and in its triage entry, and link the code lines from the issue. Do not reword such a comment to get past the check.

## CI

The Test workflow (`.github/workflows/test.yml`) runs one pull request at a time. On pull requests, the build, unit tests and live test only run when a code or build file changed, as listed in the filter of its `changes` job. When you add a file that the build or the tests depend on, add it to that filter. The skill check, each linter (`lint.yml`) and each CodeQL analysis (`codeql.yml`) also run only when their files changed. The `required` job sums up all of them: a skipped job passes, a failed one fails it. A CodeQL analysis fails on an open alert of severity `error` or of security severity high or above. Fix such an alert, or dismiss a false positive on GitHub with its reason (for example "used in tests"): a dismissed alert no longer blocks.

## Project rules

- The `plain` output of the reminder listings must stay byte for byte the same, since scripts parse it. `PrettyOutputTests` pins it.
- The error codes and exit statuses in the README's "Errors" section are a stable contract. A new failure is a new code with its own exit status.
- The JSON field table in `skills/reminders-cli/SKILL.md` lists the keys of `--format json` in the order of `EncodingKeys` in `Sources/RemindersLibrary/EKReminder+Encodable.swift`. Update it in the same order when you add or remove a key; `.github/scripts/check-skill-json-fields.sh` checks it in CI.
- Do not edit the version by hand. release-please keeps it in `version.txt`, `.release-please-manifest.json`, `Sources/RemindersLibrary/Version.swift` and `.claude-plugin/plugin.json`.
- Commit `Package.resolved` together with changes to the dependencies in `Package.swift`.

## Documentation

Keep the README (commands, options, output, errors) and `skills/reminders-cli/SKILL.md` in step with the code they describe.

## Commits

Commits follow [Conventional Commits](https://www.conventionalcommits.org).

- `feat:` and `fix:` only for changes to the shipped CLI.
- `chore:` for tooling, CI, linters and anything else that does not ship.
- `build(deps):` for updates of runtime dependencies that ship with the CLI.
- `docs:`, `test:`, `refactor:` and the other standard types where they fit.

Pull requests are squash merged with their title as the commit message, so the title must be a conventional commit too. `.github/workflows/pr-conventional-title.yml` checks it. release-please builds the release notes from these titles: only `feat`, `fix`, `perf`, `revert` and dependency updates appear there.

## Releases

Releases are automated with [release-please](https://github.com/googleapis/release-please). Merged pull requests collect in a release pull request, whose version bump follows the conventional commits. Every Monday at 09:00 UTC, `.github/workflows/automerge-schedule.yml` enables auto-merge on it, so it is squash merged once its checks pass. Merging it publishes the GitHub release with the binary and updates the Homebrew formula.
