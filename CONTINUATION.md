# milosvasic.ru CONTINUATION (resumption document, section 12.10, 11.4.127, 11.4.131)

| | |
|---|---|
| Last updated | 2026-12-29 (2.1.7 preparation; the rest was measured 2026-12-01) |
| Repository | `milos85vasic/milosvasic.ru` on GitHub (public). Declared upstreams: `Upstreams/GitHub.sh` (the older name `milos85vasic/milosvasic.net.v2`, which redirects here) and `Upstreams/GitFlic.sh` (`milosvasic/milosvasic-net-v-2`) |
| Production | https://milosvasic.ru, deployed by `.github/workflows/pages.yml` on every push to `main` |
| Next version | `VERSION` = 2.1.7 is prepared on branch `task/v2.1.7-ai-cv-title`. It needs the operator's approval; create the tag and the GitHub release before merging (`docs/RELEASING.md`), or every page footer links to a 404 |
| Latest release | 2.1.6, released 2026-12-28 (26 translation corrections in six cover letters, the German and Japanese CV PDFs and two German pages; the German, Kazakh and Korean letters are unchanged and still fail the translation review; CV sources on umbrella branch `task/v216-translation-corrections`, which lands there with the pin bump): tag `v2.1.6` on `467e5a7` (PR #37 head) and its GitHub release were created first, then PR #37 was merged as `7c5c3ca` and deployed (Pages run 52408377245, success); previous tag `v2.1.5`. Shown in every page footer by `_plugins/mv_version.rb`. See `CHANGELOG.md`, `VERSIONS.md`, `docs/RELEASING.md` |
| Workable items | None tracked in this repository |
| Roadmap item for this document | None (module-local governance only) |
| Status | Jekyll static site, 15 languages |

## 0. Resumption prompt (paste to resume)

> Resume milosvasic.ru. Read `CONTINUATION.md`, then `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` and `QWEN.md`.
> This is a PRODUCTION site and a PUBLIC repository: every merge to `main` deploys. Never disable or rename
> `.github/workflows/pages.yml`. Work on a task branch, open a pull request, get an independent review, merge with a
> merge commit, push `main` fast-forward to every declared upstream, read it back with `git ls-remote`, watch the
> Pages run and verify the live site. Never force-push. Do not write private repository names, private content or
> machine-specific paths into this repository. Re-measure every fact below before relying on it.

## 1. How to work here

- The repository is used as a submodule of the public umbrella repository `milos85vasic/vasic`. Module-local rules are in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` and `QWEN.md`; they inherit the Helix Constitution.
- Generated pages (products, expertise, portfolio, feeds, sitemap) come from the umbrella's content sources and generator (`_content*/`, `_tools/gen/`). Fix the source there as well as the rendered page here, or the next generation restores the old text.
- Observed 2026-12-01: running the generator on unchanged umbrella sources also changed `sitemap.xml`, the `feed.xml` files and `assets/od/` stylesheets. The cause was not investigated. Review a generator diff before committing it.
- The expertise pages have their own generator. After a career data change (umbrella `_content/career/`), run `python3 _tools/career/expertise_pages.py` from the umbrella root, not the full generator; `--check` exits 1 while the pages are stale. Regenerate them together with the CV PDFs: until 2.1.1 the CVs carried the new chronology and the expertise pages the old one.
- `assets/pdf/Milos_Vasic_CV_EN.pdf` is a copy of `downloads/Milos_Vasic_CV_EN.pdf`, kept for old links to that URL. The umbrella's `_tools/pdf/build-pdfs.sh en` refreshes it. `assets/pdf/Milos_Vasic_CV_FULL.pdf` was removed by operator decision 2026-12-27 and must not come back. Check both with `python3 _tools/career/check_unlinked_cv_pdfs.py --site-dir milosvasic.ru` (or `--base-url https://milosvasic.ru`).
- Build, from the umbrella root: `_tools/containers/bin/site-build -workload jekyll -build-year 2026` (runs in a `ruby:3.3` container through the Containers submodule). Build the program first if it is absent: `(cd _tools/containers && go build -o bin/site-build ./cmd/site-build)`.
- Local preview: `./start.sh --container` (see `./start.sh --help`).
- `_site/` is git-ignored. Never commit or edit it.
- `_config.yml` `exclude` keeps repository-only files off the site, including `CLAUDE.md`, `AGENTS.md`, `QWEN.md`, `GEMINI.md`, `CONTINUATION.md` and `VERSION`, and the operator-private admin and vault paths (a preventive guard). A new root-level file that must not be public has to be added there.
- The only git submodule is `Upstreamable` (a public tooling repository). The Pages workflow does not check out submodules.

## 2. Deployment

- GitHub Pages `build_type` is `workflow`; `pages.yml` is the only publish path. It stays active. This is a documented deviation of this repository from the no-CI rule (section 11.4.156), kept for production uptime.
- Every action in `pages.yml` is pinned to a full commit SHA with its release tag in a comment. To move a pin, resolve the tag to its commit with the GitHub API and use a release at least two weeks old.
- Verify after a merge, from the umbrella root:

```bash
gh run list -R milos85vasic/milosvasic.ru -L 3
python3 scripts/verify-live-site.py --base https://milosvasic.ru \
  --private-path /admin/ --private-path /downloads/vault/ \
  --private-path /CLAUDE.md --private-path /AGENTS.md --private-path /QWEN.md \
  --private-path /GEMINI.md --private-path /CONTINUATION.md --private-path /VERSION \
  --expect-version "$(cat milosvasic.ru/VERSION)" \
  --version-url-prefix https://github.com/milos85vasic/milosvasic.ru/releases/tag/v
```

## 3. State on 2026-12-01

- Pull requests 1 to 7 are merged. Their branches (`feat/website-version-footer`, `pr/i18n-ui-fixes`, `pr/launcher-flags`, `pr/mv-lang-explicit-only`, `pr/runner-flag`, `pr/pin-setup-ruby`) are still on GitHub, as are the `task/` branches of the later 2026-12-01 pull requests (automatic branch deletion is off). On 2026-12-01 none of the branches of the merged pull requests held a commit that was missing from `main`.
- The 2026-12-01 pull requests stopped publishing the repository-only files, removed a dead repository link from the HelixConstitution product page in all languages, and pinned the remaining Pages actions.
- The formerly nested private submodule was removed from this repository (commit `fb1ca3c`).

## 4. Open decisions for the operator

1. **Unused deploy credential.** The Pages `build` job still names the environment `private-vault`. That environment (restricted to `main`) holds the secret `PRIVATE_VAULT_DEPLOY_KEY`, which no workflow step reads since `fb1ca3c`. Removing the secret, the environment or the reference, and revoking the matching deploy key, are operator actions; nothing was deleted.
2. **Merged branches.** Delete or keep the merged branches described in section 3.
3. **Other published non-page files.** `/assets/css/style.css.map` answered HTTP 200 on 2026-12-01 (`_config.yml` now sets `sourcemap: never`; re-measure). `/pages/Cover_Letter.md` was deleted in 2.1.5 and answers 404; the cover letter is the page `/cover-letter/`.
4. **GitLab copy.** `gitlab.com/milos85vasic/milosvasic.ru` is not a declared upstream; on 2026-12-01 its `main` was an older commit contained in `main`. Decide whether to declare it, update it or leave it.

## Native-language review pending (2026-12-27)

No native speaker has reviewed these texts; they stay live by operator decision. Tracked as VSC-510 in the umbrella.

| Text | Languages without a native review |
|---|---|
| Site and CV text | ar, be, es, hi, kk, ko |
| Increment Loop entry | ar, be, de, es, fa, fr, hi, ja, kk, ko, ru, sr, tr, zh |
| Svord Industries, second bullet | kk (shows the English text) |
| Cover letter (`/cover-letter/<lang>/`) | ar, be, de, es, fa, fr, hi, ja, kk, ko, ru, sr, tr, zh |
