#!/usr/bin/env bash
# Builds the release tarball as published on GitHub: the universal binary and its zsh completion.
# Called by `mise run package`, which runs the `build-release` task first.
set -euo pipefail

executable=reminders
archive="$executable.tar.gz"
bin_path=$(swift build --configuration release --arch arm64 --arch x86_64 --show-bin-path)

"$bin_path/$executable" --generate-completion-script zsh > _reminders
tar -pvczf "$archive" _reminders -C "$bin_path" "$executable"
# Unpack once to check the archive and print the checksums of the archive and the binary in it.
tar -zxvf "$archive"
shasum -a 256 "$archive" "$executable"
rm "$executable" _reminders
