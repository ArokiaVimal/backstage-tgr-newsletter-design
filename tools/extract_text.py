#!/usr/bin/env python3
"""Print the text of a .docx (headings, paragraphs and hyperlinks) so it can be turned into a newsletter.

  python3 tools/extract_text.py ~/Downloads/may-content.docx
Hyperlinks are shown as  text <URL>.  Also accepts .md / .txt (printed as is).
"""
import re, sys, zipfile
import xml.etree.ElementTree as ET
if len(sys.argv) != 2: sys.exit(__doc__)
p = sys.argv[1]
if not p.lower().endswith(".docx"):
    print(open(p, encoding="utf8", errors="ignore").read()); sys.exit()
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
z = zipfile.ZipFile(p)
rels = {}
if "word/_rels/document.xml.rels" in z.namelist():
    for rel in ET.fromstring(z.read("word/_rels/document.xml.rels")):
        rels[rel.get("Id")] = rel.get("Target")
body = ET.fromstring(z.read("word/document.xml"))
def runs(el):
    s = ""
    for r in el.iter(W + "r"):
        t = "".join(x.text or "" for x in r.findall(W + "t"))
        if r.find(W + "br") is not None: t += "\n"
        b = r.find(W + "rPr/" + W + "b")
        s += f"**{t}**" if (b is not None and t.strip()) else t
    return s
for para in body.iter(W + "p"):
    out = ""
    for child in para:
        if child.tag == W + "hyperlink":
            rid = child.get(R + "id"); url = rels.get(rid, "") if rid else ""
            out += f"{runs(child)} <{url}>" if url else runs(child)
        elif child.tag == W + "r":
            out += runs(child)
    style = para.find(W + "pPr/" + W + "pStyle")
    prefix = "# " if style is not None and (style.get(W + "val") or "").lower().startswith(("heading", "title")) else ""
    if out.strip(): print(prefix + out.strip() + "\n")
