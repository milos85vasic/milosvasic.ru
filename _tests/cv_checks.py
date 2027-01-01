#!/usr/bin/env python3
"""Machine checks for the CV PDFs published under downloads/ (and for the Hindi Android spelling).

Checks (each prints PASS/FAIL lines and a final verdict):
  links       every URL printed or linked in every CV PDF answers HTTP 200 after redirects
  chronology  in each of the 15 language CVs Leica Geosystems ends 01/2020, Harness ends 07/2022 and
              Svord Industries, Enreach and Increment Loop are present
  years       no CV PDF (and no downloads/src/cv*.md) states the 16-years claim in any language; the PDFs state 15+
  pages       no expertise page (expertise/**, hub and areas in 15 languages, 165 files) states the 16-years claim,
              in text, meta description or JSON-LD (with --base and no --root the pages are fetched live, listed from the sitemap of the --base origin; otherwise read from --root or the default downloads/.. as site root)
  hindi       the old Hindi spelling of Android is absent from site sources and from the Hindi PDFs

Usage:
  python3 _tests/cv_checks.py [--dir downloads | --base https://milosvasic.ru/downloads] [--min-interval 0.25] [--offline] [check ...]
  python3 _tests/cv_checks.py --selftest

Live fetches (pages, sitemap, PDFs) and the `links` checks (each redirect hop included) are paced by --min-interval, per host (hostname only, no port; the interval applies
between two requests to the same host; requests to different hosts are not delayed by each other); only the files the
selected checks need are fetched. --min-interval must be a finite number >= 0 (0 = off); anything else is a usage error (exit 2).
Exit: 0 all checks passed, 1 a finding, 2 could not run (missing tool, network unreachable). 2 is never a pass.
Needs: pdftotext (poppler), python3 with pypdf. Nothing here runs at site build time or ships to the site.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
import urllib.request
import urllib.error

LANGS = "AR BE DE EN ES FA FR HI JA KK KO RU SR TR ZH".split()
# Hindi variant of "Android" that the site no longer uses; built from code points so this file is not itself a hit.
HI_OLD = "\u090f\u0902\u0921\u094d\u0930\u0949\u092f\u0921"
HI_NEW = "\u090f\u0902\u0921\u094d\u0930\u0949\u0907\u0921"
BIDI = dict.fromkeys(list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F)) + list(range(0x2066, 0x206A)))
URL_RE = re.compile(
    r"(?<![@\w.\-/])((?:https?://)?(?:[a-z0-9\-]+\.)+(?:com|ru|net|dev|io|org|rs|ai)(?:/[^\s\u00b7,;)\]]*)?)",
    re.I)
# end dates as they are written in the 15 languages (ASCII, Persian/Arabic digits are folded first)
JAN_2020 = [r"01/2020", r"2020\.\s*01", r"2020/01", r"2020\s*年\s*1\s*月"]
JUL_2022 = [r"07/2022", r"2022\.\s*07", r"2022/07", r"2022\s*年\s*7\s*月"]
# Svord Industries is transliterated in four languages; an Arabic transliteration cannot be matched reliably
# after PDF text extraction, so there the open-ended 2025 entry stands in for it (weaker, stated in docs).
SVORD_ALT = {"JA": "\u30b9\u30f4\u30a9\u30fc\u30c9", "KO": "\uc2a4\ubcf4\ub4dc", "HI": "\u0938\u094d\u0935\u0949\u0921\u0930\u094d\u092e",
             "AR": r"2025\s*[-\u2013]|[-\u2013]\s*2025"}


def fold(s):
    s = s.translate(BIDI)
    out = []
    for ch in s:
        if ch.isdigit() and not ch.isascii():
            out.append(str(unicodedata.digit(ch)))
        else:
            out.append(ch)
    return "".join(out)


def pdf_text(path, layout=False):
    cmd = ["pdftotext", "-q"] + (["-layout"] if layout else []) + [path, "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("pdftotext failed on %s: %s" % (path, r.stderr.strip()))
    return r.stdout


def pdf_link_uris(path):
    import pypdf
    uris = set()
    for page in pypdf.PdfReader(path).pages:
        for a in page.get("/Annots") or []:
            o = a.get_object()
            act = o.get("/A")
            if act is not None and "/URI" in act.get_object():
                uris.add(str(act.get_object()["/URI"]))
    return uris


def text_urls(text):
    # a URL broken at a hyphen at the end of a line ("tn-" / "tech.co.rs") is one URL; plain extraction drops the hyphen
    text = re.sub(r"(?<=[A-Za-z0-9])-[ \t]*\n\s*(?=[A-Za-z0-9])", "-", text)
    found = set()
    for m in URL_RE.finditer(text):
        u = m.group(1).rstrip(".:!?\u2013\u2014")
        found.add(u if u.lower().startswith("http") else "https://" + u)
    return found


class _NoFollow(urllib.request.HTTPRedirectHandler):
    """Report redirects as HTTPError instead of following them, so every hop can be paced by url_status."""
    def redirect_request(self, *a, **k):
        return None


_OPENER = urllib.request.build_opener(_NoFollow)
MAX_HOPS = 10      # same limits as urllib's own redirect handler: 10 hops, a URL seen 4 times is a loop
MAX_SAME = 4


def url_status(url, timeout=25):
    """Final HTTP status (0 = transport error). Redirects are followed by hand so each hop is paced like any request;
    a loop, too many hops, a missing Location or a non-http(s) target report the redirect's own status, as urllib did."""
    seen = {}
    for _hop in range(MAX_HOPS + 1):
        pace(url)
        try:
            code, loc = _url_hop(url, timeout)
        finally:
            pace_done(url)
        if code not in (301, 302, 303, 307, 308) or not loc:
            return code
        nxt = urllib.parse.urljoin(url, loc)
        seen[nxt] = seen.get(nxt, 0) + 1
        if urllib.parse.urlsplit(nxt).scheme not in ("http", "https") or seen[nxt] >= MAX_SAME:
            return code
        url = nxt
    return code


def _url_hop(url, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": "mv-cv-check/1"})
    try:
        with _OPENER.open(req, timeout=timeout) as r:
            return r.status, None
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location")
    except Exception:
        return 0, None


def host_key(url):
    """Pacing identity = the lowercased hostname (no port, userinfo or trailing dot): the politeness limit protects the machine,
    so LOCALHOST:80, localhost:80 and user@localhost:8080 are one host; ports are deliberately not part of the identity."""
    return (urllib.parse.urlsplit(url).hostname or "").rstrip(".")


def chronology_findings(text, lang=""):
    """Return a list of problems for one CV's text (empty list = chronology present and correct)."""
    t = " ".join(fold(text).split())
    bad = []
    for name in ("Enreach", "Increment Loop"):
        if name not in t:
            bad.append("missing employer " + name)
    if "Svord Industries" not in t and not (lang in SVORD_ALT and re.search(SVORD_ALT[lang], t)):
        bad.append("missing employer Svord Industries")
    for name, pats in (("Leica Geosystems", JAN_2020), ("Harness", JUL_2022)):
        starts = [m.start() for m in re.finditer(re.escape(name), t)]
        if not starts:
            bad.append("missing employer " + name)
            continue
        # the employer is also named in summaries; some occurrence must carry the end date in its entry
        # Arabic text extracts right-to-left: the date range precedes the employer and reads "07/2022 - 05/2021"
        # (end first); that reversed pair belongs to Harness alone (Gelato reads "07/2023 - 07/2022").
        rtl = lang == "AR" and name == "Harness" and re.search(r"07/2022\s*[-\u2013]\s*05/2021", t)
        if not rtl and not any(re.search(p, t[i:i + 140]) for i in starts for p in pats):
            bad.append("%s end date not found within any entry (expected one of %s)" % (name, pats))
    return bad


# The experience claim is "15+ years" (operator ruling D-1, 2026-12-31). After digit folding a standalone 16 (not part of a
# date such as 04/2016 or 2016, not "Android 16") is the retired claim; a standalone 15 not preceded by Android/AOSP is the live one.
N16 = re.compile(r"(?<![\d/.:\-\u2013])16(?!\d)(?!/\d)(?!\.\d)")
N15 = re.compile(r"(?<![\d/.:\-\u2013])15(?!\d)(?!/\d)(?!\.\d)")
PLATFORM = re.compile(r"(Android|AOSP|API)\s*$", re.I)


def years_findings(text, need15=True):
    t = " ".join(fold(text).split())
    bad = []
    if any(not PLATFORM.search(t[max(0, m.start() - 8):m.start()]) for m in N16.finditer(t)):
        bad.append("states the retired 16-years claim")
    if need15 and not any(not PLATFORM.search(t[max(0, m.start() - 8):m.start()]) for m in N15.finditer(t)):
        bad.append("does not state the 15-years claim")
    return bad


# Politeness toward the live site: minimum seconds between two requests to it (pages, sitemap, PDFs). 0 disables (local servers).
MIN_INTERVAL = 0.25
_last = {}


def pace(url=""):
    """Sleep so that consecutive paced requests to the same host start at least MIN_INTERVAL seconds apart."""
    import time
    h = host_key(url)
    if MIN_INTERVAL > 0:
        wait = _last.get(h, 0.0) + MIN_INTERVAL - time.monotonic()
        if wait > 0:
            time.sleep(wait)
    _last[h] = time.monotonic()


def pace_done(url=""):
    """Restart the interval when a response has been read, so the gap is measured from the end of the previous request."""
    import time
    _last[host_key(url)] = time.monotonic()


def interval_arg(text):
    """argparse type for --min-interval: a finite number >= 0 (nan, inf and negatives are rejected, not clamped)."""
    try:
        v = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError("not a number: %r" % text)
    if not (v >= 0 and v != float("inf")):
        raise argparse.ArgumentTypeError("must be a finite number >= 0 (0 = off), got %r" % text)
    return v + 0.0


def http_get(url, timeout=60):
    pace(url)
    req = urllib.request.Request(url, headers={"User-Agent": "mv-cv-check/1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    pace_done(url)
    return data


def site_origin(base):
    u = urllib.parse.urlsplit(base)
    return "%s://%s" % (u.scheme, u.netloc)


def expertise_urls(sitemap_xml, origin):
    """Expertise URLs (hub and areas, root and two-letter language prefixes) listed in a sitemap, de-duplicated."""
    rx = re.compile(r"^" + re.escape(origin) + r"/(?:[a-z]{2}/)?expertise/")
    locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap_xml)
    return sorted({u for u in locs if rx.match(u)})


def pages_findings(docs, where):
    """docs = [(label, html)]. Returns FAIL lines: a wrong page count (expected 165) and every page with the retired claim."""
    out = []
    if len(docs) != 165:
        out.append("FAIL pages: %d expertise pages found under %s, expected 165" % (len(docs), where))
    for label, html in docs:
        bad = years_findings(html, need15=False)
        if bad:
            out.append("FAIL pages %s: %s" % (label, "; ".join(bad)))
    return out


def hindi_findings(root, pdfs):
    hits = []
    for dp, dn, fn in (os.walk(root) if root else []):
        dn[:] = [d for d in dn if d not in (".git", "_site", "node_modules", "vendor")]
        for f in fn:
            # history files quote the old form on purpose, to document its removal
            if f in ("CHANGELOG.md", "VERSIONS.md", "CONTINUATION.md") and dp == root:
                continue
            if not f.endswith((".html", ".md", ".yml", ".yaml", ".json", ".xml", ".txt")):
                continue
            p = os.path.join(dp, f)
            try:
                if HI_OLD in open(p, encoding="utf-8", errors="ignore").read():
                    hits.append(p)
            except OSError:
                pass
    for p in pdfs:
        if HI_OLD in fold(pdf_text(p)):
            hits.append(p)
    return hits


def fetch_set(base, tmp):
    names = ["Milos_Vasic_CV_%s.pdf" % l for l in LANGS] + [
        "Milos_Vasic_CV_AI_Engineer_EN.pdf", "Milos_Vasic_CV_Android_Mobile_FullStack_EN.pdf"]
    for n in names:
        u = base.rstrip("/") + "/" + n
        pace(u)
        req = urllib.request.Request(u, headers={"User-Agent": "mv-cv-check/1"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        pace_done(u)
        if not data.startswith(b"%PDF"):
            raise RuntimeError("%s is not a PDF" % n)
        open(os.path.join(tmp, n), "wb").write(data)
    return tmp


def run(args):
    global MIN_INTERVAL
    MIN_INTERVAL = getattr(args, "min_interval", MIN_INTERVAL)
    for tool in ("pdftotext",):
        if subprocess.run(["which", tool], capture_output=True).returncode:
            print("CANNOT RUN: %s missing" % tool)
            return 2
    tmp = None
    d = args.dir
    checks = args.checks or ["links", "chronology", "years", "pages", "hindi"]
    # only fetch what the selected checks need: `pages` reads the sitemap and pages, never the PDFs
    need_pdfs = bool(set(checks) & {"links", "chronology", "years", "hindi"})
    if args.base and need_pdfs:
        tmp = tempfile.mkdtemp(prefix="mvcv-")
        try:
            d = fetch_set(args.base, tmp)
        except Exception as e:
            print("CANNOT RUN: fetch from %s failed: %s" % (args.base, e))
            return 2
    cvs = sorted(glob.glob(os.path.join(d, "Milos_Vasic_CV_*.pdf"))) if need_pdfs else []
    if need_pdfs and not cvs:
        print("CANNOT RUN: no CV PDFs under %s" % d)
        return 2
    fails = 0
    if "pages" in checks:
        if args.base and not args.root:
            # live mode: list the expertise pages from the live sitemap and fetch each one (no local tree involved)
            try:
                origin = site_origin(args.base)
                urls = expertise_urls(http_get(origin + "/sitemap.xml").decode("utf-8"), origin)
                docs = [(u, http_get(u).decode("utf-8", "replace")) for u in urls]
            except Exception as e:
                print("CANNOT RUN: pages fetch from %s failed: %s" % (args.base, e))
                return 2
            where = origin
        else:
            root = args.root or os.path.dirname(os.path.abspath(d))
            pages = sorted(glob.glob(os.path.join(root, "expertise", "**", "index.html"), recursive=True)
                           + glob.glob(os.path.join(root, "??", "expertise", "**", "index.html"), recursive=True))
            docs = [(os.path.relpath(p, root), open(p, encoding="utf-8").read()) for p in pages]
            where = root
        lines = pages_findings(docs, where)
        for ln in lines:
            print(ln)
        fails += len(lines)
        if not lines:
            print("PASS pages: %d expertise pages, no 16-years claim" % len(docs))
    if "chronology" in checks:
        for l in LANGS:
            p = os.path.join(d, "Milos_Vasic_CV_%s.pdf" % l)
            if not os.path.exists(p):
                print("FAIL chronology %s: file missing" % l); fails += 1; continue
            bad = chronology_findings(pdf_text(p), l)
            print(("FAIL chronology %s: %s" % (l, "; ".join(bad))) if bad else "PASS chronology %s" % l)
            fails += bool(bad)
    if "years" in checks:
        for p in cvs:
            bad = years_findings(pdf_text(p))
            print(("FAIL years %s: %s" % (os.path.basename(p), "; ".join(bad))) if bad else "PASS years %s" % os.path.basename(p))
            fails += bool(bad)
        src = None if args.base else (args.root or os.path.dirname(os.path.abspath(d)))
        for p in sorted(glob.glob(os.path.join(src, "downloads", "src", "cv*.md"))) if src else []:
            bad = years_findings(open(p, encoding="utf-8").read(), need15=False)
            print(("FAIL years %s: %s" % (os.path.relpath(p, src), "; ".join(bad))) if bad else "PASS years %s" % os.path.relpath(p, src))
            fails += bool(bad)
    if "hindi" in checks:
        # live mode (--base) has no source tree: only the fetched Hindi PDF is scanned unless --root is given
        root = args.root or (None if args.base else os.path.dirname(os.path.abspath(d)))
        hits = hindi_findings(root, [p for p in cvs if p.endswith("_HI.pdf")])
        print("FAIL hindi: old spelling in %s" % hits if hits else "PASS hindi: old spelling absent (%s)" % HI_NEW)
        fails += bool(hits)
    if "links" in checks:
        if args.offline:
            print("CANNOT RUN links: --offline"); return 2
        seen = {}
        for p in cvs:
            urls = text_urls(fold(pdf_text(p, layout=True)))
            try:
                urls |= pdf_link_uris(p)
            except Exception as e:
                print("CANNOT RUN: link annotations of %s: %s" % (p, e)); return 2
            for u in urls:
                if u.startswith("mailto:"):
                    continue
                seen.setdefault(u, []).append(os.path.basename(p))
        dead = 0
        for u in sorted(seen):
            st = url_status(u)
            if st == 0:
                st = url_status(u)  # one retry for a transient network error
            ok = st == 200
            print("%s links %s %s (in %d PDF)" % ("PASS" if ok else "FAIL", st, u, len(seen[u])))
            if not ok:
                dead += 1
                print("     in: " + ", ".join(sorted(set(seen[u]))))
        if dead and all(url_status("https://github.com") == 0 for _ in (0,)):
            print("CANNOT RUN links: network unreachable"); return 2
        fails += dead
    if tmp:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    print("VERDICT:", "FAIL (%d finding(s))" % fails if fails else "PASS")
    return 1 if fails else 0


def selftest():
    good = "Svord Industries 2025. Enreach 02/2020 - 05/2021. Increment Loop 09/2023. Harness (harness.io) 05/2021 - 07/2022. Leica Geosystems 05/2019 - 01/2020."
    assert chronology_findings(good) == [], chronology_findings(good)
    assert chronology_findings(good.replace("07/2022", "08/2022")), "wrong Harness end must be caught"
    assert chronology_findings(good.replace("01/2020", "03/2020")), "wrong Leica end must be caught"
    assert chronology_findings(good.replace("Enreach", "Xyz")), "missing employer must be caught"
    assert text_urls("TN-TECH (tn-\ntech.co.rs), Novi") == {"https://tn-tech.co.rs"}, "hyphen line break"
    assert chronology_findings("Enreach Increment Loop 2025 - Harness 07/2022 Leica Geosystems 01/2020", "AR") == []
    assert chronology_findings("Enreach Increment Loop Harness 07/2022 Leica Geosystems 01/2020", "DE"), "Svord missing must be caught"
    assert chronology_findings("Enreach Increment Loop 2025 - Leica Geosystems 01/2020 07/2022 \u2013 05/2021 Harness", "AR") == []
    assert chronology_findings("Enreach Increment Loop 2025 - Leica Geosystems 01/2020 07/2023 \u2013 07/2022 Harness", "AR"), "Gelato pair is not Harness"
    assert chronology_findings("Svord Industries Enreach Increment Loop Harness summary. Harness 05/2021 - 07/2022 Leica Geosystems 01/2020") == []
    assert chronology_findings(fold("Svord Industries Enreach Increment Loop Harness 05/2021 \u2013 07/2022 Leica Geosystems \u06f0\u06f1/\u06f2\u06f0\u06f2\u06f0")) == []
    assert chronology_findings("Svord Industries Enreach Increment Loop Harness 2022\u5e747\u6708 Leica Geosystems 2020\u5e741\u6708") == []
    assert "https://www.milosvasic.net/products/" in text_urls("Diagrams from the product pages at www.milosvasic.net/products/. Each")
    assert "https://github.com/milos85vasic" in text_urls("GitHub: github.com/milos85vasic \u00b7 x")
    assert not text_urls("Email: a@gmail.com")
    assert HI_OLD != HI_NEW and HI_OLD in "x" + HI_OLD
    ok = "Over 15 years of engineering (since 2009), 04/2016 - 01/2018, Android 16 and AOSP 15."
    assert years_findings(ok) == [], years_findings(ok)
    assert years_findings(ok.replace("Over 15", "Over 16")), "16-years claim must be caught"
    assert years_findings("\u62e5\u670916\u5e74\u4ee5\u4e0a 15"), "CJK 16 must be caught"
    assert years_findings(fold("\u0628\u06cc\u0634 \u0627\u0632 \u06f1\u06f6 \u0633\u0627\u0644 15")), "Persian-digit 16 must be caught"
    assert years_findings("Over 16+ years, 15+ years"), "16+ next to 15 must still be caught"
    assert years_findings("Android 15 AOSP 15 04/2016") == ["does not state the 15-years claim"], "platform 15 is not the claim"
    assert years_findings("Over 15 years since 2016 and 03/2016") == [], "dates must not trip the check"
    assert years_findings('<p class="mv-expertise-stat">15 languages · 10 areas · 16 years shipping</p>', need15=False), "hub stat 16 must be caught"
    assert years_findings('"description": "tooling. 16+ years shipping production software"', need15=False), "JSON-LD 16+ must be caught"
    assert not years_findings('<p>15 languages · 10 areas · 15 years shipping</p> Android 16', need15=False), "15 years / Android 16 pass"
    d = tempfile.mkdtemp()
    open(os.path.join(d, "a.md"), "w", encoding="utf-8").write("text " + HI_OLD)
    assert hindi_findings(d, []), "old Hindi spelling must be caught"
    open(os.path.join(d, "a.md"), "w", encoding="utf-8").write("text " + HI_NEW)
    assert not hindi_findings(d, []), "new spelling must pass"
    sm = ('<urlset><url><loc>https://x.test/</loc></url><url><loc>https://x.test/expertise/</loc></url>'
          '<url><loc>https://x.test/de/expertise/ai/</loc></url><url><loc>https://x.test/de/expertise/ai/</loc></url>'
          '<url><loc>https://x.test/de/cv/</loc></url><url><loc>https://other.test/expertise/</loc></url></urlset>')
    assert expertise_urls(sm, "https://x.test") == ["https://x.test/de/expertise/ai/", "https://x.test/expertise/"], "sitemap filter"
    assert site_origin("https://milosvasic.ru/downloads") == "https://milosvasic.ru", "origin from --base"
    good_docs = [("p%d" % i, "<p>15 years shipping</p>") for i in range(165)]
    assert pages_findings(good_docs, "w") == [], "165 clean pages pass"
    bad_docs = good_docs[:164] + [("p164", "<p>16 years shipping</p>")]
    assert len(pages_findings(bad_docs, "w")) == 1, "a live page saying 16 years must be caught"
    assert pages_findings(good_docs[:10], "w"), "a wrong page count (0 or 10 of 165) must be caught"
    assert pages_findings([], "w"), "zero pages must never pass"
    live_selftest()
    print("selftest PASS (links-selected, link pacing and --min-interval validation included)")
    return 0


def pacing_violations(log, min_interval, allow_pdf):
    """log = [(monotonic_time, path)] in arrival order. Returns problems: requests closer than min_interval, PDFs fetched when not wanted."""
    bad = []
    if min_interval and any(b[0] - a[0] < min_interval * 0.9 for a, b in zip(log, log[1:])):
        bad.append("requests closer than %.3fs" % min_interval)
    if not allow_pdf and any(p.endswith(".pdf") for _, p in log):
        bad.append("a PDF was fetched although only pages was requested")
    return bad


def live_selftest():
    """Runs the live (--base) path against a local HTTP server that logs arrival times (never against production)."""
    import http.server
    import threading
    import time
    log = []

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            log.append((time.monotonic(), self.path))
            if self.path == "/sitemap.xml":
                body = "<urlset>" + "".join("<url><loc>http://%s:%d/expertise/a%d/</loc></url>" % (self.server.server_address + (i,))
                                            for i in range(165)) + "</urlset>"
                body = body.encode()
            elif self.path.endswith(".pdf"):
                body = b"%PDF-1.4 fake"
            elif self.path.startswith("/expertise/"):
                body = b"<p>15 years shipping</p>"
            elif self.path.startswith("/rd/") or self.path in ("/loop", "/nolocation") or self.path.startswith("/chain"):
                code = int(self.path[4:7]) if self.path.startswith("/rd/") else 302
                loc = {"/loop": "/loop", "/nolocation": None}.get(self.path, "/rt")
                if self.path.startswith("/chain"):
                    loc = "/chain%d" % (int(self.path[6:] or 0) + 1)
                if self.path == "/rd/302x":
                    loc = "ftp://127.0.0.1/x"
                self.send_response(code)
                if loc:
                    self.send_header("Location", loc)
                self.send_header("Content-Length", "0"); self.end_headers(); return
            elif self.path == "/rt":
                body = b"ok"
            elif self.path == "/slow":
                time.sleep(0.2)
                body = b"ok"
            else:
                self.send_response(404); self.end_headers(); return
            self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/downloads" % srv.server_address[1]
    saved = globals()["MIN_INTERVAL"], dict(globals()["_last"])
    try:
        def go(interval, checks, pace_off=False):
            del log[:]
            ns = argparse.Namespace(checks=checks, dir=tempfile.mkdtemp(), base=base, root=None, offline=True, min_interval=interval)
            orig = globals()["pace"]
            if pace_off:
                globals()["pace"] = lambda *a: None
            try:
                rc = run(ns)
            finally:
                globals()["pace"] = orig
            return rc, list(log)
        rc, lg = go(0.02, ["pages"])
        assert rc == 0, "pages-only live run against the local server must pass, rc=%s" % rc
        assert len(lg) == 166, "pages-only requests sitemap + 165 pages only, got %d" % len(lg)
        assert pacing_violations(lg, 0.02, allow_pdf=False) == [], pacing_violations(lg, 0.02, allow_pdf=False)
        assert MIN_INTERVAL == 0.02, "run() must apply --min-interval"
        del log[:]
        tmp = tempfile.mkdtemp()
        fetch_set(base, tmp)
        assert len(log) == 17 and pacing_violations(log, 0.02, allow_pdf=True) == [], "PDF fetches must be paced (17 requests)"
        assert MIN_INTERVAL == 0.02, "run() must apply --min-interval"
        _, lg0 = go(0, ["pages"], pace_off=True)
        assert pacing_violations(lg0, 0.02, allow_pdf=False), "MUTATION throttle removed must be caught"
        assert pacing_violations(lg + [(lg[-1][0] + 1, "/downloads/Milos_Vasic_CV_EN.pdf")], 0.02, allow_pdf=False), \
            "MUTATION PDFs fetched for a pages-only run must be caught"
        # links selected => PDFs fetched (offline: stops with rc 2 right after the fetch, before any link is probed)
        rc, lg = go(0.02, ["links"])
        assert rc == 2 and sum(p.endswith(".pdf") for _, p in lg) == 17, "MUTATION links dropped from the PDF-needing checks must be caught"
        # link checks are paced per host: 6 back-to-back probes of one host, and none of them delaying another host
        lk = base.replace("/downloads", "/l")
        del log[:]
        for i in range(6):
            url_status(lk + str(i))
        assert pacing_violations(list(log), 0.02, allow_pdf=True) == [], "link checks must be paced"
        del log[:]
        globals()["pace_done"], pd = (lambda u="": None), globals()["pace_done"]
        globals()["pace"], pc = (lambda u="": None), globals()["pace"]
        try:
            for i in range(6):
                url_status(lk + str(i))
        finally:
            globals()["pace"], globals()["pace_done"] = pc, pd
        assert pacing_violations(list(log), 0.02, allow_pdf=True), "MUTATION unpaced url_status must be caught"
        # redirect hops are requests: each goes through pace/pace_done, status is the final one, failures keep the redirect's code
        for code in (301, 302, 303, 307, 308):
            del log[:]
            assert url_status(lk.replace("/l", "/rd/%d" % code)) == 200, "%d redirect must end at the target's 200" % code
            assert [pth for _, pth in log] == ["/rd/%d" % code, "/rt"] and pacing_violations(list(log), 0.02, allow_pdf=True) == [], \
                "%d: a redirect and its target must be paced like two requests" % code
        del log[:]
        assert url_status(lk.replace("/l", "/loop")) == 302 and len(log) == MAX_SAME, "redirect loop stops after %d visits with the redirect status" % MAX_SAME
        del log[:]
        assert url_status(lk.replace("/l", "/chain")) == 302 and len(log) == MAX_HOPS + 1, "endless chain stops at the hop limit with the redirect status"
        assert url_status(lk.replace("/l", "/nolocation")) == 302, "redirect without Location reports its status"
        assert url_status(lk.replace("/l", "/rd/302x")) == 302, "redirect to a non-http scheme reports its status"
        assert url_status(lk.replace("/l", "/missing")) == 404 and url_status("http://127.0.0.1:1/") == 0, "plain 404 and transport error unchanged"
        # host identity: case, default/explicit port, userinfo and trailing dot do not create separate pacing keys
        hk = {host_key(u) for u in ("http://LOCALHOST:8080/a", "http://localhost/b", "https://user:pw@Localhost:443/c", "http://localhost./d")}
        assert hk == {"localhost"}, hk
        assert host_key("http://a.test/") != host_key("http://b.test/"), "different hosts stay independent"
        del log[:]
        url_status("http://LOCALHOST:%d/k1" % srv.server_address[1]); url_status("http://localhost:%d/k2" % srv.server_address[1])
        assert len(log) == 2 and pacing_violations(list(log), 0.02, allow_pdf=True) == [], "LOCALHOST and localhost are one host for pacing"
        # the gap is measured from the END of the previous request: a slow response (0.2 s) must still be followed by a full interval
        MI = globals()["MIN_INTERVAL"]; globals()["MIN_INTERVAL"] = 0.05
        try:
            del log[:]
            url_status(lk.replace("/l", "/slow")); url_status(lk.replace("/l", "/slow"))
            assert len(log) == 2 and log[1][0] - log[0][0] >= 0.2 + 0.05 * 0.9, "gap must be measured from the end of the previous (slow) request"
        finally:
            globals()["MIN_INTERVAL"] = MI
        t0 = time.monotonic()
        pace("http://a.test/x"); pace_done("http://a.test/x"); pace("http://b.test/x")
        assert time.monotonic() - t0 < 0.015, "a request to another host must not wait for the first host's interval"
        # --min-interval validation
        for bad in ("nan", "-1", "-0.5", "inf", "-inf", "abc", ""):
            try:
                interval_arg(bad)
            except argparse.ArgumentTypeError:
                continue
            raise AssertionError("MUTATION --min-interval %r must be rejected" % bad)
        assert interval_arg("0") == 0.0 and interval_arg("0.25") == 0.25 and interval_arg("-0") == 0.0, "0 and positive values stay valid"
        for bad in ("nan", "-1", "inf"):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--min-interval=" + bad, "pages"], capture_output=True, text=True)
            assert r.returncode == 2 and "min-interval" in r.stderr, "CLI must reject %s with usage error rc 2, got %s" % (bad, r.returncode)
        _, lg_off = go(0, ["pages"])
        assert len(lg_off) == 166, "--min-interval 0 disables pacing but still fetches the same URLs"
    finally:
        globals()["MIN_INTERVAL"] = saved[0]
        globals()["_last"].clear(); globals()["_last"].update(saved[1])
        srv.shutdown()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("checks", nargs="*", choices=["links", "chronology", "years", "pages", "hindi"])
    ap.add_argument("--dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "downloads"))
    ap.add_argument("--base")
    ap.add_argument("--root")
    ap.add_argument("--min-interval", type=interval_arg, default=0.25,
                    help="minimum seconds between requests to the same host, site and link checks (default 0.25 = max 4 req/s per host; 0 disables, for local servers; nan, inf and negatives are rejected)")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    sys.exit(selftest() if a.selftest else run(a))
