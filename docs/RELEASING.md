# Releasing the website

The site is live production (GitHub Pages, `build_type=workflow`; merging to `main` deploys). Releases are
cut by the operator side only after review and live validation. Agents never merge and never create tags.

## How the footer link resolves
`_plugins/mv_version.rb` reads `VERSION` (strict semver) and the footer (`_layouts/default.html`) renders
`v<VERSION>` linking to `https://github.com/milos85vasic/milosvasic.ru/releases/tag/v<VERSION>`.
**That page is a 404 until the tag exists and a GitHub release is created from it.** Deploying a bumped
`VERSION` before the release exists ships a dead footer link to every page in every language.

## Order of operations (do not reorder)
1. Choose the version (semver): fixes only = PATCH; new user-visible features = MINOR; breaking = MAJOR.
2. Edit `VERSION`, add a `CHANGELOG.md` section (cite PR numbers / SHAs), add the `VERSIONS.md` row marked PLANNED.
3. Sync docs: `README.md`, `CONTINUATION.md` (version, tag, date).
4. Build with the container route (umbrella `_tools/containers/bin/site-build -workload jekyll`) and validate the
   built `_site`: footer shows `v<VERSION>`; every `sitemap.xml` URL maps to a built file (200 when served); PDFs
   under `downloads/` start with `%PDF`; no dead internal links; `404.html` present and noindex.
5. Review, then merge (merging deploys). **Preferably create the tag and GitHub release immediately before/with
   the merge window, or accept a short window of a dead footer link; never leave it.**
6. With explicit operator approval, create the annotated tag `v<VERSION>` on the merge commit and push it to
   EVERY upstream (github and gitflic, fast-forward only, never force).
7. Read back per upstream: `git ls-remote --tags <url> 'v<VERSION>*'` must show the tag (and `^{}` peeled commit
   equal to the merge commit) on each.
8. Create the GitHub release: `gh release create v<VERSION> --repo milos85vasic/milosvasic.ru --title ... --notes-file <changelog section>`.
   Confirm `curl -sI https://github.com/milos85vasic/milosvasic.ru/releases/tag/v<VERSION>` returns 200.
9. Update the `VERSIONS.md` row (tag, commit, release, upstreams) and `CHANGELOG.md` heading from UNRELEASED to
   the real tag; land via a follow-up PR.
10. Post-release live check on https://milosvasic.ru: footer text and link, sitemap URLs 200, PDFs `%PDF`,
    custom 404 on a bogus path, no dead internal links.
