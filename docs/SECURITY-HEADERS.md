# HTTP security response headers — structural-impossibility record (D-2)

| Field | Value |
|---|---|
| Revision | 1 |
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

## Why structural
GitHub Pages is a static host with no configuration surface for response headers: neither `_config.yml`, a
`_headers` file (a Netlify/Cloudflare Pages convention) nor the workflow-based deploy (`actions/deploy-pages`)
changes how the Pages edge (Fastly/Varnish, per the headers above) answers. The repository ships none of those
files and the live responses carry none of the headers. UNCONFIRMED: this PR did not re-read the latest GitHub
Pages documentation; the statement rests on the live measurement above plus the recorded premise of decision D-2.
Re-read https://docs.github.com/pages before relying on it (§11.4.99).

## Posture instead (§11.4.112(4))
HTTPS is enforced (301 above); the site is static, with no cookies, forms or authentication; its
`Access-Control-Allow-Origin: *` is the Pages default for public static content. The residual exposure is
clickjacking (no frame-ancestors/X-Frame-Options), no HSTS (first-visit downgrade window) and no enforced CSP.

## What CAN be done inside Pages — assessed, NOT implemented in this PR
Measured on the live home page: 6 `<script>` elements (2 inline, 1 `application/ld+json`, the rest same-origin
`defer` files) and 30 `style="..."` attributes.

| Option (`<meta http-equiv>` in `_layouts/`) | Works? | Benefit | Risk |
|---|---|---|---|
| `Content-Security-Policy` meta | Partly. `frame-ancestors`, `report-uri`, `sandbox` are ignored in meta | Could restrict `script-src`/`connect-src`/`img-src` | Inline scripts and 30 inline styles force `'unsafe-inline'` (or hashes; nonces are impossible on a static host), cutting the value; a wrong policy breaks production in 15 languages |
| `<meta name="referrer" content="strict-origin-when-cross-origin">` | Yes | Limits outbound referrer leakage (current browsers already default to this) | Low; marginal gain |
| HSTS / X-Frame-Options via meta | **No** — header-only | none | none |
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
Review date: 2027-06-30 (re-run the `curl -sI` measurements above and compare).

## Tracker item text (for the umbrella tracker batch)
"milosvasic.ru: HSTS/CSP/X-Frame-Options/Referrer-Policy not sent by GitHub Pages — Won't-fix
`structurally-impossible` (record: `docs/SECURITY-HEADERS.md`); open follow-ups: header-adding proxy/admin host,
assess meta referrer/CSP in a separate PR."
