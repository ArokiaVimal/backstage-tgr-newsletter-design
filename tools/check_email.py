#!/usr/bin/env python3
"""Lint a TGR newsletter HTML file against the email-safety rules in docs/LESSONS-LEARNED.md.

Usage:  python3 tools/check_email.py issues/2026-05-may/newsletter.html
Exit code 1 if any ERROR is found. Uses only the Python standard library (Pillow optional).
"""
import hashlib, os, re, sys
from html.parser import HTMLParser

path = sys.argv[1] if len(sys.argv) > 1 else None
if not path or not os.path.exists(path):
    sys.exit("Usage: python3 tools/check_email.py <path-to-newsletter.html>")

html = open(path, encoding="utf8").read()
folder = os.path.dirname(os.path.abspath(path))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors, warnings = [], []
E = errors.append
W = warnings.append

no_comments = re.sub(r"<!--.*?-->", "", html, flags=re.S)
no_conditional = re.sub(r"<!--\[if.*?<!\[endif\]-->", "", html, flags=re.S)

# 1. leftover template tokens / placeholders
for t in sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", html))):
    E("Unfilled template token: " + t)
n = len(re.findall(r'href="#"', no_comments))
if n:
    W(f'{n} placeholder link(s) href="#" - replace with real URLs before sending')

# 2. structure
class P(HTMLParser):
    TAGS = ("table", "tr", "td", "div", "center", "body", "html")
    def __init__(self):
        super().__init__(); self.stack = []; self.err = []
    def handle_starttag(self, t, a):
        if t in self.TAGS: self.stack.append(t)
    def handle_endtag(self, t):
        if t in self.TAGS:
            if not self.stack or self.stack[-1] != t: self.err.append(t)
            else: self.stack.pop()
p = P(); p.feed(no_comments)
if p.err or p.stack:
    E(f"Unbalanced tags (stray closers: {p.err[:5]}, unclosed: {p.stack[:5]})")

# 3. images
for tag in re.findall(r"<img\b[^>]*>", no_comments):
    src = re.search(r'src="([^"]*)"', tag)
    src = src.group(1) if src else ""
    if " alt=" not in tag: E("Image without alt attribute: " + src)
    if not re.search(r'\swidth="\d+"', tag):
        E(f'Image needs a pixel width attribute (width="NNN"): {src}')
    if re.search(r'\swidth="\d+%"', tag):
        E(f'Image uses width="NN%" - Outlook desktop renders it at native size. Use a pixel width: {src}')
    if src.lower().endswith(".svg"): E("SVG images are not supported in email clients: " + src)
    if src.startswith("assets/") and not os.path.exists(os.path.join(folder, src)):
        E("Missing asset file: " + src)

# unchanged template placeholders still in use
tmpl_assets = os.path.join(root, "template", "assets")
PLACEHOLDERS = ["video-thumbnail.jpg", "article-1.jpg", "article-2.jpg", "ebook-image.jpg", "logo-left.png", "logo-right.png"]
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
if os.path.isdir(tmpl_assets):
    ph = {md5(os.path.join(tmpl_assets, f)) for f in PLACEHOLDERS if os.path.exists(os.path.join(tmpl_assets, f))}
    for src in set(re.findall(r'src="(assets/[^"]+)"', no_comments)):
        fp = os.path.join(folder, src)
        if os.path.exists(fp) and md5(fp) in ph:
            E("Template placeholder image still in use (replace it): " + src)

# image weight
total = 0
for f in os.listdir(os.path.join(folder, "assets")) if os.path.isdir(os.path.join(folder, "assets")) else []:
    fp = os.path.join(folder, "assets", f); size = os.path.getsize(fp); total += size
    if size > 600 * 1024: E(f"Image too heavy ({size//1024} KB): {f}")
    elif size > 250 * 1024: W(f"Image is large ({size//1024} KB), consider compressing: {f}")
print(f"Images folder total: {total//1024} KB")

# 4. size (Gmail clips messages above ~102 KB of HTML)
kb = len(html.encode()) / 1024
print(f"HTML size: {kb:.1f} KB")
if kb > 100: E("HTML is over 100 KB - Gmail will clip the message")
elif kb > 80: W("HTML is over 80 KB - getting close to Gmail's ~102 KB clipping limit")

# 5. forbidden / risky CSS and tags
for pat, why in [(r"<script", "scripts are stripped by email clients"),
                 (r'<link[^>]+rel="stylesheet"', "external stylesheets are stripped"),
                 (r"@import", "@import is not supported"),
                 (r"display:\s*(flex|grid)", "flexbox/grid are not supported in Outlook/Gmail"),
                 (r"float:\s*(left|right)", "floats are unreliable in email"),
                 (r"position:\s*(absolute|fixed)", "absolute/fixed positioning is not supported"),
                 (r"<svg|<video|<iframe|<form", "this element is not supported in email"),
                 (r"linear-gradient|radial-gradient", "gradients are not supported in Outlook; use a solid colour or an image")]:
    if re.search(pat, no_comments): E(f"Forbidden: {pat} ({why})")

# 6. required head/body pieces
need = [('name="viewport"', "viewport meta"), ('name="color-scheme" content="light dark"', 'color-scheme meta must be "light dark"'),
        ("prefers-color-scheme: dark", "dark-mode media query"), ("[if mso]", "Outlook (MSO) conditional wrapper"),
        ('id="body"', 'body id="body" (Gmail fix)'), ("display:none; max-height:0", "hidden preheader"),
        ("$[LI:UNSUBSCRIBE]$", "unsubscribe merge tag"), ("$[LI:VIEWINBROWSER]$", "view-in-browser merge tag"),
        ("zoho.com/terms.html", "Terms link"), ("zoho.com/privacy.html", "Privacy link"),
        ("border-collapse:collapse !important", "table reset")]
for needle, label in need:
    if needle not in html: E("Missing: " + label)
if 'content="light only"' in html: E('color-scheme "light only" disables dark-mode support - use "light dark"')

# 7. bulletproof buttons: every inline-block button needs a VML twin for Outlook
btns = len(re.findall(r"display:inline-block;[^\"]*background-color", no_comments))
vml = len(re.findall(r"<v:roundrect", html))
if btns != vml: W(f"{btns} CSS button(s) vs {vml} VML button(s) - each button needs both versions (see template)")

# 8. rounded + bordered tables need border-collapse:separate
for m in re.finditer(r"<table\b[^>]*style=\"([^\"]*)\"", no_comments):
    st = m.group(1)
    if re.search(r"border:\s*\d+px", st) and "border-radius" in st and "border-collapse:separate" not in st:
        E("Bordered table with border-radius needs 'border-collapse:separate !important' inline (global reset ignores radius)")

# 9. links
for m in re.finditer(r'<a\b([^>]*)href="([^"]+)"([^>]*)>', no_comments):
    attrs, href = m.group(1) + m.group(3), m.group(2)
    if href.startswith("http://$[") or href == "#" or href.startswith("mailto:"): continue
    if href in ("https://www.zoho.com/terms.html", "https://www.zoho.com/privacy.html"): continue   # fixed footer links
    if href.startswith(("https://www.instagram.com", "https://www.linkedin.com", "https://x.com", "https://www.youtube.com")): continue
    if 'target="_blank"' not in attrs or "noopener" not in attrs:
        W(f'Link without target="_blank" rel="noopener noreferrer": {href}')
    if "live.zoho.in" in href and "src=" in href:
        E("Do not append src= to Zoho Webinar (live.zoho.in) links - Zoho Webinar uses its own src token: " + href)
    elif re.search(r"[?&]src=", href):
        W("Link carries a src= tracking parameter - confirm that is wanted: " + href)
    if "#" in href and "?" in href and href.index("#") < href.index("?"):
        E("Query string must come BEFORE the #anchor: " + href)
    if href.startswith("http://") and "$[" not in href: W("Non-HTTPS link: " + href)

# 10. typography
text = re.sub(r"<[^>]+>", " ", no_comments)
if re.search(r"\w'\w", re.sub(r"&[a-z]+;", "", text)):
    W("Straight apostrophe(s) in visible text - use &rsquo; for typographic quotes")
if re.search(r"font-size:\s*(\d+)px", no_comments):
    small = [int(x) for x in re.findall(r"font-size:\s*(\d+)px", no_comments) if int(x) < 14 and int(x) != 0 and int(x) != 1]
    if small: W(f"Very small text sizes in use: {sorted(set(small))}px (body copy should be 16px/24px)")

print()
for e in errors: print("ERROR  ", e)
for w in warnings: print("WARN   ", w)
print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
sys.exit(1 if errors else 0)
