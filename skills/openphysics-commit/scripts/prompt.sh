#!/bin/sh
# Run from prepare-commit-msg. Leave explicit messages and merges alone.
set -eu
case "${2-}" in ''|template) ;; *) exit 0 ;; esac
test -f .openphysics/research/contributions.json || exit 0
comment=$(git config --get core.commentChar || printf '#')
test "$comment" != auto || exit 0
printf '\n%s OpenPhysics: update the credited author’s log, create a new one, or skip maintenance/pure moves.\n%s Link, create or revise chips, including open questions. For research, stage the entry and add one Contribution-ID: <stable-id> trailer.\n%s If the log needs edits, cancel this commit and use $openphysics-commit.\n' "$comment" "$comment" "$comment" >> "$1"
