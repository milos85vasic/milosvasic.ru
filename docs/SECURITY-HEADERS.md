# HTTP security response headers — structural-impossibility record (D-2)

| Field | Value |
|---|---|
| Revision | 2 |
| Date | 2026-12-31 |
| Status | Won't-fix: `structurally-impossible` (constitution §11.4.112, pin `ac64696d2665`) |
| Scope | Response headers of `https://milosvasic.ru/` served by GitHub Pages (`build_type=workflow`) |
| Revisit trigger | See "Expiry / revisit" below |

## Scope statement (§11.4.112(5))
Proven impossible: setting **custom HTTP response headers** (HSTS, CSP, X-Frame-Options, Referrer-Policy,
X-Content-Type-Options, Permissions-Policy) on responses **served directly by GitHub Pages**. Not covered, and
therefore NOT closed by this record: (a) adding the headers through a different serving layer (proxy/CDN/own
host), (b) the meta-tag subset (assessed below, not implemented), (c) HSTS preload. Each is tracked as an open
option, not as impossible.

## Evidence — live measurement, 2026-12-31T22:40Z (`curl -sI`)
Home page `https://milosvasic.ru/` (HTTP/2 200). The header set returned:
```
server: GitHub.com
content-type: text/html; charset=utf-8
access-control-allow-origin: *
cache-control: max-age=600
via: 1.1 varnish
x-served-by: cache-vie6371-VIE
vary: Accept-Encoding
(plus etag, last-modified, expires, x-github-request-id, x-github-edge-region, x-cache, x-timer, x-fastly-request-id, content-length)
```
404 page `https://milosvasic.ru/nonexistent-xyz-404/` (HTTP/2 404): same shape, same `server: GitHub.com`,
`access-control-allow-origin: *`, none of the headers below.
PDF `https://milosvasic.ru/downloads/Milos_Vasic_CV_AI_Engineer_EN.pdf` (HTTP/2 200): `content-type: application/pdf`,
`content-length: 341604`, none of the headers below.

`egrep -ic 'strict-transport|content-security|x-frame|referrer-policy|x-content-type'` over the home-page headers: **0**.
Absent on all three responses: `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options`,
`Referrer-Policy`, `X-Content-Type-Options`, `Permissions-Policy`.
Also measured: `http://milosvasic.ru/` answers `301` (HTTPS is enforced by Pages), and the home page carries no
`<meta http-equiv>` and no `<meta name="referrer">` today.

## Why structural (sources read 2026-12-31, latest versions fetched)
- GitHub Community discussion #54257, "HTTP Headers (e.g. Content-Security-Policy) on Pages"
  (https://github.com/orgs/community/discussions/54257). Replies by a GitHub maintainer account (`yoannchaudet`):
  2023-05-02 "We don't support this feature today so a `meta` tag unfortunately is the only way."; 2023-05-08
  "We want to get there eventually. No ETA unfortunately at the moment while this has not been prioritized.";
  2024-07-10 "This is not an area that is being prioritized at the moment unfortunately." These are community-forum
  replies, not GitHub documentation. That thread does not mention a `_headers` file; the `_headers` file
  (a Netlify/Cloudflare Pages convention) is not used by this repository, and we found no source saying Pages honors it.
- Corroboration only (HSTS), discussion #142836 (https://github.com/orgs/community/discussions/142836): accepted
  answer by a community member (not GitHub staff) 2024-10-31: "GitHub Pages doesn't directly support custom
  headers like HSTS"; suggests Cloudflare in front of a custom domain.
- docs.github.com/en/pages was read (https://docs.github.com/en/pages): no page or section on configuring HTTP
  response headers, security headers or HSTS appeared in the fetched content; the nearest article, "Securing your
  GitHub Pages site with HTTPS", covers the HTTP-to-HTTPS redirect only. Absence in one fetched index page is
  not proof that no deeper article exists: UNCONFIRMED beyond that page.
- Live measurement above: none of the headers are sent. The Pages edge is Fastly/Varnish, inferred from the
  `x-fastly-request-id` and `via: 1.1 varnish` headers.

## Posture instead (§11.4.112(4))
HTTPS is enforced (301 above); the site is static. `grep` over `_layouts/` and `assets/js/` finds no
`document.cookie` and no `<form>`; the only client storage is `localStorage` keys `mv-theme` and `mv-lang`.
`Access-Control-Allow-Origin: *` is sent by Pages on all three measured responses. The residual exposure is
clickjacking (no frame-ancestors/X-Frame-Options), no HSTS (first-visit downgrade window) and no enforced CSP.

## What CAN be done inside Pages — assessed, NOT implemented in this PR
Measured on the live home page (2026-12-31, `curl -s | grep -o '<script[^>]*>'`): 8 `<script>` elements (2 inline,
1 `application/ld+json`, 5 same-origin: motion.js, i18n.js, main.js, articles.js, downloads.js) and 30 `style="..."` attributes.

| Option (`<meta http-equiv>` in `_layouts/`) | Works? | Benefit | Risk |
|---|---|---|---|
| `Content-Security-Policy` meta | Partly. W3C CSP3 §3.3 (https://www.w3.org/TR/CSP3/, read 2026-12-31): "Neither are the `report-uri`, `frame-ancestors`, and `sandbox` directives" supported in a meta element; `Content-Security-Policy-Report-Only` is also unsupported there | Could restrict `script-src`/`connect-src`/`img-src` | Inline scripts and 30 inline styles force `'unsafe-inline'` (or hashes; nonces are impossible on a static host), cutting the value; a wrong policy breaks production in 15 languages |
| `<meta name="referrer" content="strict-origin-when-cross-origin">` | Yes; MDN documents `<meta name="referrer">` | Little: MDN (read 2026-12-31) says `strict-origin-when-cross-origin` is already the default when no policy is specified | Low; marginal gain |
| HSTS / X-Frame-Options via meta | **No**. RFC 6797 §8.5: "UAs MUST NOT heed http-equiv="Strict-Transport-Security" attribute settings on <meta> elements"; MDN X-Frame-Options: a meta tag "has no effect" (both read 2026-12-31) | none | none |
| Frame-busting JS | Yes, weak | Partial clickjacking mitigation | JS-dependent, bypassable via `sandbox`; not a substitute |

Any layout change needs its own PR, the Playwright suite and a live check, because `_layouts/` ships to every page.

## Lift path
1. **Proxy/CDN in front of Pages** (DNS change to a CDN that can add response headers). Needs an operator decision
   on DNS and a CDN account; Pages stays the origin.
2. **Staged admin host (VPS)** designed in the umbrella admin spec (umbrella PR #260; job_seeker #568-#569):
   could front the site and set the headers once built. UNCONFIRMED that the design covers milosvasic.ru.
3. HSTS preload only after (1) or (2) sends `Strict-Transport-Security` with `includeSubDomains; preload` on the apex.

## Expiry / revisit
Reopen only with NEW cited evidence (§11.4.112(3), §11.4.7): Pages gains header control, or (1)/(2) lands.
Latest-source check (§11.4.99): the sources above were read on 2026-12-31; the newest maintainer reply is 2024-07-10.
Review date: 2027-06-30 (re-run the `curl -sI` measurements above and compare).

## Tracker item text (for the umbrella tracker batch)
"milosvasic.ru: HSTS/CSP/X-Frame-Options/Referrer-Policy not sent by GitHub Pages — Won't-fix
`structurally-impossible` (record: `docs/SECURITY-HEADERS.md`); open follow-ups: header-adding proxy/admin host,
assess meta referrer/CSP in a separate PR."
