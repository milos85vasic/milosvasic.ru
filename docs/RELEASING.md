# Releasing the website

The site is live production (GitHub Pages, `build_type=workflow`; merging to `main` deploys). A release is cut
only after an independent review and local validation of the exact PR head; the live site is verified after the
merge (step 8). Agents may merge a pull request after an independent review GO.

> **Per-release approval (operator decision, 2026-12-23).** Agents may create the tag and the GitHub release only
> after the operator's explicit approval, each time; approval for one release does not carry over to the next.
> `v2.1.0` was cut by an agent on that approval.

## How the footer link resolves
`_plugins/mv_version.rb` reads `VERSION` (strict semver) and the footer (`_layouts/default.html`) renders
`v<VERSION>` linking to `https://github.com/milos85vasic/milosvasic.ru/releases/tag/v<VERSION>`.
**That page is a 404 until the tag exists and a GitHub release is created from it.** Deploying a bumped
`VERSION` before the release exists ships a dead footer link to every page in every language.

## Order of operations (do not reorder)
1. Choose the version (semver): fixes only = PATCH; new user-visible features = MINOR; breaking = MAJOR.
2. Edit `VERSION`, add a `CHANGELOG.md` section (cite PR numbers / SHAs), add the `VERSIONS.md` row marked PLANNED.
3. Sync docs: `CONTINUATION.md` (version, tag, date) and any other document naming the version.
4. Build the PR head with the container route (umbrella `_tools/containers/bin/site-build -workload jekyll`) and
   validate the built `_site`: footer shows `v<VERSION>`; every `sitemap.xml` URL maps to a built file (200 when
   served); PDFs under `downloads/` start with `%PDF`; no dead internal links; `404.html` present and noindex.
   Also run the CV/PDF checks (they need `pdftotext` and `python3` with `pypdf`; nothing in `_tests/` is published):
   `python3 _tests/cv_checks.py --selftest && python3 _tests/cv_checks.py` (exit 0 pass, 1 finding, 2 could not run;
   2 is never a pass). They assert that every URL printed or linked in every CV PDF answers 200, that no CV states the retired "16 years" claim (`years`; the wording is "15+ years") and that each of the 15
   language CVs shows Leica Geosystems ending 01/2020, Harness ending 07/2022 and Svord Industries, Enreach and Increment
   Loop, and that the old Hindi spelling of Android (see `HI_OLD` in the script) appears nowhere in the sources or the
   Hindi PDFs. A release that touches a PDF or a Hindi text must pass all three.
   Independent review of that exact head.
5. RELEASE FIRST, merge last. With explicit operator approval, create the annotated tag `v<VERSION>` on the
   reviewed FINAL PR head SHA (the branch must receive no pushes after tagging; tag only the final approved head).
   Push it fast-forward only (never force) to EVERY upstream (github and gitflic) and read back on each:
   `git ls-remote --tags <url> 'v<VERSION>*'` must show the tag and the peeled `^{}` commit equal to that head.
6. Create the GitHub release from that tag (`gh release create v<VERSION> --repo milos85vasic/milosvasic.ru
   --verify-tag --title ... --notes-file <changelog section>`) and confirm
   `curl -sI https://github.com/milos85vasic/milosvasic.ru/releases/tag/v<VERSION>` returns 200. Do not proceed
   until it does: merging earlier would ship a dead footer link on every page.
7. Only then merge with a merge commit (not squash/rebase), so the tag commit is an ancestor of the merge commit.
8. Verify the deploy (also `python3 _tests/cv_checks.py --base https://milosvasic.ru/downloads`, which fetches all
   17 CV PDFs live and, for `pages`, the 165 expertise pages listed in the live `/sitemap.xml`, and runs the checks on them; without
   `--root` nothing is read from a local tree, and a fetch failure is exit 2, never a pass; requests, including the link checks and every redirect hop, are paced at one every 0.25 s per host (host = lowercased hostname, the port is not part of it; gap measured from the end of the previous request; max 4 per second to any one host, `--min-interval`, a finite number >= 0, 0 only for local test servers), so fetching the 165 pages and 17 PDFs takes about 50 s (the whole command about 2 minutes with the link checks, measured 118 s on 2027-01-01), and a selection such as `pages` fetches only what it needs): `pages.yml` run green; live footer shows `v<VERSION>` and links to the existing release in
   several languages; every sitemap URL 200; PDFs `%PDF`; branded 404 on a bogus path; `/docs/`, `/CHANGELOG.md`,
   `/VERSIONS.md` and `/VERSION` return 404; no dead internal links.
9. Follow-up PR: update the `VERSIONS.md` row (merge commit, upstream read-backs, release) and change the
   `CHANGELOG.md` heading from UNRELEASED to the released form.
