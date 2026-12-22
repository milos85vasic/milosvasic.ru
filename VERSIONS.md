# Version log

One row per website release: version, date, tag, commit, upstreams carrying the tag. Rows are written
only from read-back evidence (`git ls-remote --tags`). The `VERSION` file must equal the newest tagged row
once released. Companion: `CHANGELOG.md`, `docs/RELEASING.md`.

Upstreams (from `Upstreams/*.sh`): `github` = `git@github.com:milos85vasic/milosvasic.ru.git`,
`gitflic` = `git@gitflic.ru:milosvasic/milosvasic-net-v-2.git`.

| Version | Date | Tag | Commit (tagged PR head; merge commit is added in the follow-up PR) | GitHub release | github | gitflic |
|---|---|---|---|---|---|---|
| 2.1.0 | 2026-12-22 (prepared) | **PLANNED / UNTAGGED** (`v2.1.0`; operator approval required) | PENDING: final approved PR head (tag is created on it BEFORE the merge) | **MISSING until created from the tag, BEFORE the merge** | not tagged | not tagged |
| 2.0.0 | 2026-11-24 | `v2.0.0` (annotated) | `e8ea2b1` | exists (Latest at preparation time) | tag present | tag present (read back 2026-12-22) |

The tags `vasic-1.0.0-dev-0.0.N` on this repo are umbrella cascade tags, not site releases; ignore them for the footer.
