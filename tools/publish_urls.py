#!/usr/bin/env python3
"""Rewrite relative assets/ paths to absolute URLs for sending.

Email clients can only load images from public URLs. Upload the issue's assets/ files to your image host
(keeping the same file names), then:

  python3 tools/publish_urls.py issues/2026-05-may/newsletter.html --base-url https://example.com/tgr/2026-05/ -o issues/2026-05-may/newsletter.send.html

If your sending tool (e.g. Zoho Campaigns) re-hosts images for you, paste the original newsletter.html and let it upload instead.
"""
import argparse, os, re
ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("--base-url", required=True); ap.add_argument("-o", "--out", required=True)
a = ap.parse_args()
html = open(a.html, encoding="utf8").read()
base = a.base_url.rstrip("/") + "/"
files = sorted(set(re.findall(r'(?:src|href)="assets/([^"]+)"', html)))
out = re.sub(r'((?:src|href)=")assets/', lambda m: m.group(1) + base, html)
open(a.out, "w", encoding="utf8").write(out)
folder = os.path.dirname(os.path.abspath(a.html))
print(f"Wrote {a.out}. Upload these files so that each exists at {base}<name>:")
for f in files: print("  ", f, "" if os.path.exists(os.path.join(folder, "assets", f)) else "   <-- MISSING locally")
