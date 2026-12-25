---
name: archive-maintenance
description: Sync or troubleshoot the PIONEER archives and GitHub clones, maintain downloaders, or rebuild and diagnose the local OCR and semantic indexes. Use for archive operations rather than ordinary research.
---

# Maintain the private archives

Choose the smallest operation that satisfies the request. Searching existing
material does not require a network sync. Run from the repository root with
`dissertation-tools` activated.

| Need | Command |
|---|---|
| Inspect local coverage | `python scripts/archive/context_index.py stats` |
| Index local changes offline | `make index` |
| Install the pinned model and build embeddings | `make semantic` |
| Update GitHub clones and index | `make github` |
| Update all four sources and index | `make sync` |
| Inspect options for one service | `python scripts/archive/sync_NAME.py --help` with `elogs`, `indico`, `pioneerdoc` or `github` |

For a single-source sync, run its script with the relevant selection, then
`make index` if the user needs updated search. The README documents credentials,
selection flags and archive layouts. Keep secrets in the root `.env` or shell.
Check presence without printing values. The unencrypted private ZIP includes
the index, Git clones and local archive files.

## Preserve the existing sync behavior

- The combined run uses two workers. ELOG precedes PIONEER Doc and Indico
  precedes GitHub. Avoid launching separate downloads on top of it. Respect
  login failures and HTTP 429 stops. Report incomplete sources without
  repeatedly retrying credentials.
- Document downloads skip MP4s and files over 256 MB by default. Check
  exclusions and permissions before diagnosing a missing file. Use the
  narrowest appropriate override. Git clones use SSH and fast-forward updates.
  Preserve modified checkouts and the original `.snapshots/` exports.
- The combined script indexes successful downloads even after a source
  failure. Check the final exit status and individual failed steps.
  Rebuilding the index cannot recover an attachment that was never downloaded.
- Check `stats` after indexing. Unchanged files should be reused on a second
  build. A file without text can still appear by filename. Verify OCR against
  the original scan. For interrupted embeddings, rerun `make index`.
- For changes to the Python tools, run `python -m pytest -q tests` and test
  the relevant CLI. Use fixtures for login, failure and retry behavior.
