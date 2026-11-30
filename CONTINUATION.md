# milosvasic.ru CONTINUATION (resumption document, section 12.10, 11.4.127, 11.4.131)

| | |
|---|---|
| Last updated | 2026-11-28 (drafted by agent; awaiting operator review) |
| Repository | `milos85vasic/milosvasic.ru` (GitHub, `origin`), mirror `gitlab.com/milos85vasic/milosvasic.ru` (`gitlab`) |
| Authoritative task list | None module-local; work is driven by the umbrella `vasic` and the Jekyll site build pipeline |
| Workable items | None tracked in this module (no `docs/workable_items.db` here) |
| Roadmap item for this document | None (module-local governance only) |
| Status | ACTIVE — Jekyll static site, 15 languages, version 2.0.0; local build via `_tools/containers/bin/site-build -workload jekyll` |

## 0. Resumption prompt (paste to resume)

> Resume milosvasic.ru. Read `CONTINUATION.md`, then `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and `QWEN.md` for module-local rules.
> The site is Jekyll source; `_site/` is git-ignored and untracked. Build with `_tools/containers/bin/site-build -workload jekyll -build-year 2026`
> (runs inside `ruby:3.3` container through the Containers submodule §11.4.76). No `bundle`/`jekyll` on host PATH. Never edit `_site/` directly.
> Open feature branches: `pr/gitignore-admin-vault-2026-11-24`, `pr/mv-lang-explicit-only` (identical, both add private-vault guard + mv-lang persist fix),
> `pr/i18n-ui-fixes` (empty, no diff vs main), `pr/launcher-flags`, `pr/runner-flag`, `feat/website-version-footer`, `override/jev-hosted-only`.
> `pr/gitignore-admin-vault-2026-11-24` and `pr/mv-lang-explicit-only` are duplicates — keep one, close the other. `pr/i18n-ui-fixes` is empty — close it.
> C7 blocker: `_private` is a nested gitlink (`github.com/vasic-digital/milosvasic_ru_private`) inside an owned submodule — §11.4.28(C) forbids this.
> Operator must decide: hoist `_private` to project root (declare in `.gitmodules` + `helix-deps.yaml`) or record an alternative.
> Bound by umbrella override: hosted TypeSafe Jev decision model only — no local decision models (§11.4.279-§11.4.286 override).
> Every commit carries a `Roadmap-Item:` trailer where applicable.

## 1. How to work here

- Module-local rules: see `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `QWEN.md` — all inherit the Helix Constitution via `find_constitution.sh`.
- No CI/CD at this module level (11.4.156): enforcement is local via the umbrella pre-push hook.
- Build: `_tools/containers/bin/site-build -workload jekyll -build-year 2026` (containerised, §11.4.76). Host lacks `bundle`/`jekyll`.
- Serve: `_container/compose.serve.yml` for local preview.
- `_site/` is git-ignored and untracked — never commit it, never edit it directly.
- Operator-private material: `/admin/`, `/downloads/vault/`, `/assets/js/vault*.js`, `/assets/css/admin-console.css`, `/matrix.tsv`, `/_layouts/admin_console.html`
  are git-ignored AND excluded from Jekyll builds (preventive guard against accidental publication).
- `_private/` is an empty nested gitlink (C7 violation, see section 3) — do not populate it from this tree.

## 2. Open feature branches (status and recommended action)

| Branch | Diff vs main | Recommended action |
|---|---|---|
| `pr/gitignore-admin-vault-2026-11-24` | +24/-3 (3 files) | MERGE — adds private-vault guard to `.gitignore`, `_config.yml`, fixes mv-lang persist bug in `assets/js/main.js` |
| `pr/mv-lang-explicit-only` | IDENTICAL to above | CLOSE — duplicate of `pr/gitignore-admin-vault-2026-11-24` |
| `pr/i18n-ui-fixes` | EMPTY (no diff) | CLOSE — no changes vs main |
| `pr/launcher-flags` | Large i18n/UI across HTML + `_data/ui.json` + `assets/js/i18n.js` | REVIEW — language-switcher persistence and UI label updates |
| `pr/runner-flag` | Large i18n/UI + `_container/verify-runner-flag.sh` + `README.md` removal | REVIEW — overlaps with `pr/launcher-flags`; check for conflicts |
| `feat/website-version-footer` | Removes `_container/` files + `README.md` content + i18n changes | REVIEW — removes container tooling; confirm intentional |
| `override/jev-hosted-only` | 53KB — removes assets, `_plugins/mv_version.rb`, `VERSION`, `_layouts` changes | REVIEW — large asset removal; verify intent |

## 3. Governance gaps (operator decisions required)

### C7 `_private` nested gitlink (BLOCKER for umbrella PR merge)

`_private` is a nested gitlink to `github.com/vasic-digital/milosvasic_ru_private` inside the owned `milosvasic.ru` submodule.
§11.4.28(C) forbids an owned submodule nesting a further own-org submodule. The directory is currently EMPTY (submodule not initialised).

Required operator decision: hoist `_private` to the project root (e.g. `milosvasic.ru-private/` or `submodules/milosvasic.ru-private/`)
and declare it in the umbrella `.gitmodules` + `helix-deps.yaml`, OR record an alternative resolution. Until decided, the umbrella PR
`pr/root-fixes-2026-11-27` cannot merge (C7 FAIL in `verify-governance-cascade.sh`).

### `override/jev-hosted-only` branch

Carries the umbrella's hosted TypeSafe Jev override (§11.4.279-§11.4.286). Review whether this branch's changes (asset removal, `_plugins/mv_version.rb`
deletion, `VERSION` change) are intentional before any merge.

## 4. Build verification

The containerised Jekyll build path is the only working one on this host:

```bash
_tools/containers/bin/site-build -workload jekyll -build-year 2026
```

This builds `milosvasic.ru/_site/` inside the `ruby:3.3` container (Debian 13) through the Containers submodule, with gems in the named volume
`vasic-sites_jekyll-bundle`. Host `bundle`/`jekyll` are absent — this is an environment limitation, not a defect.

## 5. How to resume, concretely

```bash
# From the umbrella root
cd milosvasic.ru
git fetch origin
git checkout main

# To work on a branch
git checkout -b pr/<slug> origin/main

# Build the site (containerised)
cd /home/milosvasic/Projects/vasic
_tools/containers/bin/site-build -workload jekyll -build-year 2026

# Gates (run from umbrella root)
bash scripts/verify-governance-cascade.sh   # will FAIL on C7 until _private hoist is decided
```
