# Releasing the website

The site is live production (GitHub Pages, `build_type=workflow`; merging to `main` deploys). Releases are
cut by the operator side only after review and live validation. Agents never merge and never create tags.

> **Note (2026-12-23), wording pending an operator decision.** Creating the tag and the GitHub release requires
> explicit operator approval each time; approval for one release does not carry over to the next. `v2.1.0` was cut by
> an agent on such an approval, given for that release only. This differs from the sentence above, which is left
> unchanged until the operator decides how the rule should read.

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
8. Verify the deploy: `pages.yml` run green; live footer shows `v<VERSION>` and links to the existing release in
   several languages; every sitemap URL 200; PDFs `%PDF`; branded 404 on a bogus path; `/docs/`, `/CHANGELOG.md`,
   `/VERSIONS.md` and `/VERSION` return 404; no dead internal links.
9. Follow-up PR: update the `VERSIONS.md` row (merge commit, upstream read-backs, release) and change the
   `CHANGELOG.md` heading from UNRELEASED to the released form.
