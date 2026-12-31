# README.pdf rebuild (VSC-507)

RED (before, `red-before.txt`, from the committed 2025-07-23 Chromium PDF): Harness "from 03/2020 until 12/2024",
Leica Geosystems "from 02/2016 until 02/2020"; no Enreach, Svord Industries or Increment Loop entry in the same form.

GREEN (after, `green-after.txt`): rebuilt from the current `README.md` with the repository's own toolchain
(`pandoc 3.11` -> `downloads/src/ats.css` -> `weasyprint 69.0`): Harness 05/2021 - 07/2022, Enreach 02/2020 - 05/2021,
Leica Geosystems 05/2019 - 01/2020, Svord Industries from 2025, Increment Loop from 09/2023. The stale strings
`12/2024` and `02/2016` count 0.

`README.pdf` is listed under `exclude:` in `_config.yml` and is not served: `curl -s -o /dev/null -w '%{http_code}'
https://milosvasic.ru/README.pdf` answered 404 on 2026-12-31. This change therefore cannot alter the live site.
Layout differs from the 2025 file (ATS single-column style instead of the browser print style); README phones and old
contacts are left as they are (decisions RB-196, RB-221).

## Excerpts (pdftotext -layout)
```
# before
44:      Harness - Belgrade, Serbia (full-time), from 03/2020 until 12/2024, The SDK Developer
52:      Leica Geosystems - Heerbrugg, Switzerland (full-time), from 02/2016 until 02/2020 [TECHNOLOGY:
# after
33: • Harness - Belgrade, Serbia (full-time), from 05/2021 until 07/2022, SDK Developer, Staff Software
38: • Enreach (formerly Summa) - Belgrade, Serbia (full-time), from 02/2020 until 05/2021, Lead
42: • Leica Geosystems - Heerbrugg, Switzerland (full-time), from 05/2019 until 01/2020, Software
62: • Svord Industries - Kazakhstan, remote (contract), from 2025, Android AOSP Engineer
68: • Increment Loop - Belgrade, Serbia (contract, part-time), from 09/2023, Software Engineer
```
