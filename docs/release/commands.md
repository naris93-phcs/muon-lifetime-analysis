# Proposed Git and release commands

These commands are prepared for review and have **not** been executed. Run only after the owner explicitly approves the relevant action, derived-data sharing and MIT copyright attribution. No history rewrite is proposed. Review the staging manifest and validation report first.

## Commit and pull request

```bash
git switch -c codex/release-v4.0.0
git add --pathspec-from-file=docs/release/staging-paths.txt
git diff --cached --stat
git diff --cached --check
git commit -m "release: prepare reproducible v4.0.0 calibrated analysis"
git push -u origin codex/release-v4.0.0
gh pr create --base main --head codex/release-v4.0.0 --title "Prepare reproducible v4.0.0 calibrated analysis" --body-file docs/release/PR_DESCRIPTION.md
```

An optional split into focused commits may use these messages instead:

- `refactor: integrate dataset-bound calibrated workflow and portable CLI`
- `test: add synthetic detector calibration and likelihood regressions`
- `docs: prepare v4.0.0 science reproducibility and release notes`
- `chore: archive obsolete diagnostics and exclude private data`

## Merge and release after review and explicit approval

```bash
gh pr merge codex/release-v4.0.0 --merge
git switch main
git pull --ff-only origin main
git tag -a v4.0.0 -m "Cosmic Muon Lifetime Analysis v4.0.0"
git push origin v4.0.0
gh release create v4.0.0 --verify-tag --title "Cosmic Muon Lifetime Analysis v4.0.0" --notes-file docs/release/v4.0.0.md
```

The merge command is subject to repository protections/review. `--verify-tag` prevents automatic creation of an unexpected release tag. See the official [merge](https://cli.github.com/manual/gh_pr_merge) and [release](https://cli.github.com/manual/gh_release_create) command documentation. If publication timing changes, update the release notes and citation release date only after the release decision.

## Required authenticated recheck before execution

GitHub CLI was unavailable during final local preflight. Install it separately and authenticate before using the proposed `gh` commands. Check authenticated releases, including drafts, for a conflicting tag before publication:

```bash
gh auth status
gh api --paginate repos/naris93-phcs/muon-lifetime-analysis/releases --jq '.[] | select(.tag_name == "v4.0.0") | {tag_name, draft, prerelease, html_url}'
git ls-remote --heads --tags origin
```

The anonymous release endpoint returned 404 and the remote tag listing had no v4.0.0 tag; that does not exclude an owner-only draft. A matching draft must be reviewed before any release creation. The commands above inspect state only; every mutation in this document still requires explicit authorization.
