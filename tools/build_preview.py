#!/usr/bin/env python3
"""Render the template with the ORIGINAL DESIGN content (template/sample-content.json = the April 2026 PDF/Figma copy)
and the real April images, so the design can be previewed without {{TOKENS}} or grey placeholders.

  python3 tools/build_preview.py
Writes template/preview/index.html            (designer image hero - matches the PDF exactly)
       template/preview/index-live-hero.html  (default live-text hero used for new issues)
Run it again whenever template/tgr-newsletter-template.html or sample-content.json changes.
Preview: cd template/preview && python3 -m http.server 8800   ->  http://localhost:8800/index.html
"""
import json, os, re, shutil
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tdir = os.path.join(root, "template")
out = os.path.join(tdir, "preview")
html = open(os.path.join(tdir, "tgr-newsletter-template.html"), encoding="utf8").read()
c = json.load(open(os.path.join(tdir, "sample-content.json"), encoding="utf8"))

# 1. repeat the intro paragraph block once per paragraph
pat = re.compile(r"[ \t]*<!-- ====== BLOCK: INTRO-PARAGRAPH \(repeatable\) ====== -->.*?<!-- ====== END BLOCK: INTRO-PARAGRAPH ====== -->\n", re.S)
blocks = pat.findall(html)
base = blocks[0]
repeated = "".join(base.replace("{{PARAGRAPH_1}}", p) for p in c["PARAGRAPHS"])
first = True
def sub(m):
    global first
    if first:
        first = False; return repeated
    return ""
html = pat.sub(sub, html)

# 2. fill tokens
for k, v in c.items():
    if k.startswith("_") or k == "PARAGRAPHS": continue
    html = html.replace("{{" + k + "}}", v)
left = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", html)))
if left: raise SystemExit("Tokens without sample content: " + ", ".join(left))

# 3. variants
hero_img = '''  <!-- ====== BLOCK: HERO (designer image version) ====== -->
  <tr>
    <td style="background-color:#191fd8; padding:0; font-size:0; line-height:0;">
      <img src="assets/hero.jpg" width="600" alt="Zoho Backstage. The Green Room Newsletter, %s. %s" style="display:block; width:100%%; max-width:600px; height:auto; border:0;">
    </td>
  </tr>
  <!-- ====== END BLOCK: HERO ====== -->
''' % (c["MONTH_YEAR"], c["HEADLINE"])
hero_pat = re.compile(r"[ \t]*<!-- ====== BLOCK: HERO .*?<!-- ====== END BLOCK: HERO ====== -->\n", re.S)
variants = {"index.html": hero_pat.sub(lambda m: hero_img, html), "index-live-hero.html": html}

# 4. assets: template statics + the real April images
if os.path.exists(out): shutil.rmtree(out)
shutil.copytree(os.path.join(tdir, "assets"), os.path.join(out, "assets"))
april = os.path.join(root, "issues", "2026-04-april", "assets")
for f in ["hero.jpg", "video-thumbnail.jpg", "article-1.jpg", "article-2.jpg", "ebook-image.jpg", "logo-left.png", "logo-right.png"]:
    shutil.copy(os.path.join(april, f), os.path.join(out, "assets", f))
for name, body in variants.items():
    open(os.path.join(out, name), "w", encoding="utf8").write(body)
print("Preview written to template/preview/ :", ", ".join(variants))
