# Changelog

All notable changes to the milosvasic.ru website. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/). The version is the committed `VERSION` file
(single source of truth, validated by `_plugins/mv_version.rb`) and is shown in the site footer, linking to the
GitHub release `v<VERSION>`.

Every 2.1.0 entry below is reconstructed from merged pull requests and commits between tag `v2.0.0` (`e8ea2b1`,
2026-11-24) and `61d759b` (PR #23, 2026-12-21). PR numbers refer to `milos85vasic/milosvasic.ru`.

## [Unreleased]

CV wording only; `VERSION` is unchanged (no tag or release was created; a 2.1.9 patch release needs the operator's approval, see `docs/RELEASING.md`).

### Fixed
- 15 language CV PDFs plus the Android / mobile full-stack CV PDF said "16+ years" ("Over 16 years", "Über 16 Jahre", 16年, ...). Operator ruling D-1: the wording is "15+ years" (the AI Engineer CV, the page description and `_config.yml` already said it). Rebuilt from the corrected sources with the repo's own scripts; for each PDF the extracted text differs from the old one in exactly that one line. `downloads/src/cv*.md` corrected too. The site pages' `assets/js/i18n.js` and `expertise/` pages still say 16+ and are NOT part of this change (open item).

### Added
- `_tests/cv_checks.py` check `years`: fails when any CV PDF, or any `downloads/src/cv*.md`, states the 16-years claim in any language, or when a PDF lacks the 15-years claim; selftest now has 12 mutations.

## [2.1.8] - 2026-12-31 (tag `v2.1.8`, commit `3fd1596`, merge commit `a131774`)

Release: https://github.com/milos85vasic/milosvasic.ru/releases/tag/v2.1.8 (published 2026-12-31T20:20:14Z); merged as PR #41 (`a131774bda51bd699684c7b05a84bdf35bf6b4cd`), deployed by Pages run 53032375368 (success).

Patch bump: one address in one PDF, and checks that keep the CV PDFs honest. No page, layout or style change; the
wording of the live site is unchanged ("15+ years" stays).

### Fixed
- AI Engineer CV PDF (`downloads/Milos_Vasic_CV_AI_Engineer_EN.pdf`): the architecture-diagram section no longer names
  `www.milosvasic.net/products/`, which answers 404 (there is no product index page). It now links the product page
  `https://milosvasic.ru/products/helixagent.html` as an example, which answers 200. The 2.1.7 known gap is closed.

### Added
- `_tests/cv_checks.py` (not published; Jekyll skips `_tests/`): `links` (every URL printed or linked in every CV PDF
  answers 200), `chronology` (in each of the 15 language CVs Leica Geosystems ends 01/2020, Harness ends 07/2022 and
  Svord Industries, Enreach and Increment Loop are present) and `hindi` (the old Hindi spelling of Android is absent from
  the sources and the Hindi PDFs), plus `--selftest` with seven mutations that must be caught and `--base <url>` to run
  the same checks on the live PDFs. `docs/RELEASING.md` now requires them (step 4) and runs them live (step 8).
- Measured before the fix, on the 2.1.7 tree and on the live site: chronology PASS 15/15, Hindi PASS, links FAIL on the
  one address above. So the earlier "7 CV languages not probed" and "one old Hindi spelling left" gaps were measured
  and are closed: the only remaining hit for the old spelling in the repository was the 2.1.6 changelog line that
  documents its removal (the check skips the history files by name).

### Known gaps
- The AI Engineer CV's Gelato and Deploy Inc. entries still say little more than the job title, and the Android CV does
  not carry the full portfolio. Both need facts from the operator before they can be written.
- The generator change for the AI CV lives in the umbrella (`_tools/cv_android/build_ai.py`); it must land there too, or
  the next rebuild of that PDF restores the 404 address.

## [2.1.7] - 2026-12-29 (tag `v2.1.7`, commit `8a9cb98`)

Patch bump: one job title in one PDF; no page, layout or style change.

### Fixed
- AI Engineer CV PDF (`downloads/Milos_Vasic_CV_AI_Engineer_EN.pdf`): the youngculture AG job is now titled "Senior
  Software Engineer, mobile team", as in the career profile and the Android CV. It said "Senior Software Engineer"
  (operator decision of 2026-12-28; the CV script reads the title from the profile since umbrella PR #248).

### Known gaps
- The same PDF names www.milosvasic.net/products/ as the source of its diagrams. That address answers 404; the single
  product pages work.
- Its Gelato and Deploy Inc. entries say little more than the job title.

## [2.1.6] - 2026-12-28 (tag `v2.1.6`, commit `467e5a7`)

Patch bump: translation corrections only; no feature, layout or style change. They come from the per-language review of
2026-12-28 (umbrella PR #244). By operator decision of 2026-12-28 only corrections with text from the translation engine
are included, and only in letters that pass both AI reviewers. Of these 26 strings, 22 are whole engine strings; in the
other 4, engine words were put into the existing sentence.

### Fixed
- Cover letter in Arabic, Belarusian, Japanese, Persian, Russian and Turkish: 20 strings, among them the Persian "four
  closed ecosystems", which now says package ecosystems.
- German CV PDF: three jobs were called "befristet" (fixed-term); they are "auf Vertragsbasis" (contract). The Increment
  Loop entry on the German Android and Mobile pages has the same wording.
- Japanese CV PDF: two jobs were called 契約社員 (fixed-term employee); they are 契約 (contract).

### Known gaps
- The German, Kazakh and Korean letters are unchanged since 2.1.5. They have a FAIL in the translation review, and their
  corrections wait for a working translation route.
- 48 corrections are held back: 40 hand edits, and 8 engine strings for the German and Korean letters. The six changed
  letters therefore keep some errors too. The umbrella record `docs/qa/translation-review-2026-12-28-v2.1.6/` lists
  every string.
- The Spanish, French, Hindi, Serbian and Chinese letters are unchanged and have some of the same defects.
- No native speaker has reviewed the 14 translations yet; they are listed in `CONTINUATION.md`.

## [2.1.5] - 2026-12-28 (tag `v2.1.5`, commit `906a26c`)

The cover letter is now a page instead of a PDF (PR #35). It adds pages, which `docs/RELEASING.md` makes a minor bump;
the patch number is an operator decision.

### Added
- `/cover-letter/` and `/cover-letter/<lang>/`: a cover letter for Android and mobile roles in 15 languages, linked from
  the hero of every home page, with hreflang and sitemap alternates.

### Removed
- The 15 public cover-letter PDFs (`downloads/Milos_Vasic_Cover_Letter_*.pdf`) and `pages/Cover_Letter.md` (operator
  decision 2026-12-27). Their URLs answer 404. The download chooser no longer offers a cover letter.

### Fixed
- The hero button carries the same name as the page it opens in Arabic, Belarusian, Hindi, Kazakh, Korean and Serbian.

### Known gaps
- The 14 translations are machine translations (HelixTranslate pipeline) with a correction pass by an agent. No native
  speaker has reviewed them yet; they are listed in `CONTINUATION.md`.
- The language switcher on a cover-letter page opens the home page of the chosen language, not the letter.

Generated from umbrella branch `task/v215-cover-letter-tooling`: `_tools/gen -what home` (15 home pages, byte-identical)
and `_tools/gen` (`sitemap.xml`, without the `404.html` entry it adds). The cover-letter pages are edited directly in
this repository.

## [2.1.4] - 2026-12-28 (tag `v2.1.4`, commit `832eead`)

Patch bump: content correction only; no feature, layout or style change.

### Fixed
- Hindi spelling of Android is one form site-wide: एंड्रॉइड (the variant एंड्रॉयड is gone) in the Hindi articles,
  product pages, expertise pages, feed and `assets/js/i18n.js`.
- `assets/js/i18n.js` Hindi `work.more` writes the project name in Latin script, "Android-Toolkit", matching the
  Hindi Android-Toolkit article (it had the half-transliterated "Android-टूलकिट").
- Kazakh Svord Industries entry, second bullet (`exp.svord.b2`): the text had no verb. It now shows the English text
  as a fallback on the three Kazakh pages that carry it.
- Increment Loop is back in the CV (Software Engineer, contract, part-time, Belgrade, 09/2023 - Present; the Yuno
  application, Android and Kotlin; text from the old site): the Android and Mobile expertise pages in 15 languages,
  the 15 CV PDFs, the Android and AI CV PDFs, the CV sources in `downloads/src` and the README.
- Harness ends 07/2022, not 12/2024, on every expertise page, in every CV PDF and in the README, so it no longer
  overlaps Gelato (07/2022 - 07/2023).
- Gelato is listed above Harness in the CV PDFs, `downloads/src` and the README, because it is the more recent job.
- The five legacy `downloads/src/cover-letter*.md` sources (they said "Most recently, at Harness (2020-2024)") are
  deleted and dropped from `downloads/src/build-pdfs.sh`.

### Known gaps
- The Kazakh Svord Industries second bullet is English until a native speaker supplies a correct translation.
- Six languages (ar, be, es, hi, kk, ko) are live without a native-speaker review (operator decision: keep live,
  review later).
- The 14 localized Increment Loop texts have no native-speaker review yet.
- The published cover-letter PDFs are not rebuilt here (the Hindi one keeps the old Android spelling); 2.1.5
  replaces them with pages.

### Docs
- `CONTINUATION.md` no longer lists `/pages/Cover_Letter.md` as published; it answers 404 (it is excluded in `_config.yml`).

Generated from umbrella branch `task/v214-cv-sources`: `_tools/career/expertise_pages.py` (the expertise tree is
byte-identical to its output), `_tools/render-articles.sh` (hi), `_tools/gen -what products` (hi, 4 pages),
`_tools/pdf/build-pdfs.sh` (15 CV PDFs), `_tools/cv_android` (2 PDFs), `_tools/gen` (`sitemap.xml`, without the
`404.html` entry it adds). Old contact details were left as is (operator decision).

## [2.1.3] - 2026-12-27 (tag `v2.1.3`, commit `3ced8c4`)

Patch bump: content correction and the removal of one obsolete file; no feature, layout or style change.

### Removed
- `/assets/pdf/Milos_Vasic_CV_FULL.pdf` (operator decision 2026-12-27). The URL answers 404. No page linked to it.

### Fixed
- `/assets/pdf/Milos_Vasic_CV_EN.pdf` now serves the current English CV, a byte copy of
  `downloads/Milos_Vasic_CV_EN.pdf`. No page links to it, but it still answered with the January 2025 CV:
  "Increment Loop" and outdated dates for Harness, Leica Geosystems and Bosch.
- The Hindi Android and Mobile pages, the Hindi CV PDF and the Hindi Android-Toolkit article write the project name
  "Android-Toolkit" in Latin script.
- `sitemap.xml`: `lastmod` is the date of each page's last commit again. The set of URLs is unchanged.

### Contact details no longer published in these files
- The current CV has no phone numbers and no links to social networks. Both old files printed a Serbian mobile number,
  LinkedIn and Xing. FULL also printed a second (Russian) phone number, a different email address, Telegram, TenChat,
  VK, GitFlic and Gitee.

Generated from umbrella branch `task/replace-old-cv-pdfs`: `_tools/career/expertise_pages.py` (2 pages),
`_tools/pdf/build-pdfs.sh` (`Milos_Vasic_CV_HI.pdf`), `_tools/render-articles.sh` (1 article), `_tools/gen`
(`sitemap.xml`, without the `404.html` entry it adds).

## [2.1.2] - 2026-12-27 (tag `v2.1.2`, commit `11b8f77`)

Patch bump: content correction only; no feature, layout or style change.

### Fixed
- Android AOSP, React Native and Android expertise pages, in all 15 languages, now list a job each that the English
  CV describes with that technology: Svord Industries, Gelato and Red Elf respectively.
- Arabic, Hindi and Korean pages and CV PDFs write the company names Enreach and Summa in Latin script everywhere;
  the headings transliterated them while other text said "Enreach".
- Spanish pages and CV PDF keep the Bosch product name "Connected Vehicles SDK" instead of translating it.
- Belarusian and Kazakh CV PDFs, and the Belarusian Android and Mobile pages, no longer say that the web projects at
  Tehnicom Solutions were Android apps.
- Generated from umbrella `dac5f42b4eeb` with `_tools/career/expertise_pages.py` (53 pages) and
  `_tools/pdf/build-pdfs.sh` (six CV PDFs: AR, BE, ES, HI, KK, KO).

### Docs (not published on the site)
- `README.md` and the older CV sources `downloads/src/cv*.md` carry the 2026-12-11 career chronology of the published
  CVs. They still listed "Increment Loop" and outdated dates for Harness, Leica Geosystems and Bosch.

## [2.1.1] - 2026-12-26 (tag `v2.1.1`, commit `28fe6e0`)

Patch bump: content correction only; no feature, layout or style change.

### Fixed
- (#27, `3181d09`) The 10 expertise area pages, in all 15 languages (150 pages), now carry the 2026-12-11 career chronology that
  the published CV PDFs already use. They still showed the previous one: an employer the CV does not list
  ("Increment Loop", on the Android and Mobile pages) and outdated roles and dates for Harness, TN-TECH, Leica
  Geosystems and Bosch. The Android and Mobile pages gain the CV entries they lacked: Svord Industries, Enreach,
  Deploy Inc., youngculture AG and Tehnicom Solutions, plus Gelato and Red Elf on the Mobile page. Only the
  Experience and Timeline sections changed.
- (#27) Independent-review corrections to those pages, 48 of the 150: the Enreach "(formerly Summa)" label is
  localized in 13 languages (Spanish keeps English, as its CV does); wording fixed in Arabic, German, Turkish,
  Belarusian, Kazakh and Russian; the Spanish Harness title now matches the Spanish CV ("Staff"). Final pages are
  generated from umbrella `30bdbd327b4f` with `_tools/career/expertise_pages.py`.

## [2.1.0] - 2026-12-23 (tag `v2.1.0`, commit `85323b8`)

Minor bump: the range adds user-visible features (branded 404 page, new CV variants, new `start.sh` modes) and
no breaking change, so MINOR rather than PATCH.

### Added
- Branded 404 page replacing the generic GitHub Pages one (#18, `f6ec26b`).
- Downloads: EN CVs for "AI Engineer" and "Android / Mobile Full-Stack" (#14, `2e7edb9`).
- Downloads: CV PDFs in 14 languages carrying the 2026-12-11 chronology (#20, `690a6aa`, `e182be0`).
- `start.sh --runner=NAME` / `--container` to serve Jekyll in a container (#2, `cbc12ac`).
- Private read-only submodule `_private` for operator-sensitive vault material; not published (#6, `3f1caea`; a temporary proof workflow was added and removed again within the same PR, `f82c93f`).

### Changed
- Localized pages keep the visitor in their language when navigating (#16, `ffef07e`).
- Expertise nav link is translated on a client-side language switch (#13, `b5927b0`).
- Section eyebrow stacks above its title; non-breaking hyphen in the CV variant label (#15, `96b9f9e`).
- CV variant rows get square corners, gap and nowrap badge (#14, `52fe076`).
- Language preference `mv-lang` is persisted only on an explicit switcher choice (#5, `14b2d8b`).

### Fixed
- Serbian home spells "инжењер" (ekavian), not Russian "инженер" (#17, `7199118`).
- FA/AR CV and Portfolio PDFs: correct RTL footer page counter (#21, `3840a3d`).
- FA/SR CV PDFs: "Staff" wording for fa, "Водећи програмер" for sr (#22, `01a9c2f`); fa "Lead developer"
  wording regenerated (#23, `4d00e4b`, VSC-475).
- Per-language review fixes for shared UI strings and footer (#4, `c96f19a`, VSC-423).
- `start.sh --help` prints usage; unknown arguments exit 2 before any side effect (#3, `6483c43`).
- Dead `vasic-digital/HelixConstitution` link dropped from products pages in 15 languages (#10, `4544de3`).
- The raw cover-letter Markdown and the CSS source map are no longer published (#12, `f4eae6a`).
- Governance files and `VERSION` are no longer served on the site (#8, `04b68e9`).

### SEO
- Branded 404 is `noindex` and carries no canonical (#19, `fb2718b`).

### CI / Docs / Governance (not user-visible)
- Pages actions pinned to full commit SHAs, `ruby/setup-ruby` included (#7 `db1bce3`, #9 `4c541ea`). `pages.yml`
  behaviour unchanged.
- `CONTINUATION.md` added and later rewritten to measured facts (`1063e19`, #11 `b6cd633`, `8fccfb3`).
- Nested `_private` gitlink hoisted to the umbrella root (`fb1ca3c`).
- Release process documented (`docs/RELEASING.md`), `CHANGELOG.md` and `VERSIONS.md` introduced.

## [2.0.0] - 2026-11-24 (tag `v2.0.0`, commit `e8ea2b1`)

- Footer shows the website version, linked to its GitHub release; `VERSION` is the single source (#1).
- Earlier history: tags `v0.9.0-baseline`, `v1.0.0` ... `v1.8.0` (no changelog was kept before 2.0.0; see
  `git tag` and the GitHub releases).
