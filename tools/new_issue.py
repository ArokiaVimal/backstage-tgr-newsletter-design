#!/usr/bin/env python3
"""Create a new issue folder from the template.

  python3 tools/new_issue.py 2026-05-may
Creates issues/2026-05-may/newsletter.html + assets/ (static assets and placeholder images).
"""
import os, shutil, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) != 2: sys.exit(__doc__)
dest = os.path.join(root, "issues", sys.argv[1])
if os.path.exists(dest): sys.exit("Already exists: " + dest)
os.makedirs(dest)
shutil.copy(os.path.join(root, "template", "tgr-newsletter-template.html"), os.path.join(dest, "newsletter.html"))
shutil.copytree(os.path.join(root, "template", "assets"), os.path.join(dest, "assets"))
print("Created", dest)
print("Next: fill every {{TOKEN}} in newsletter.html, replace the placeholder images in assets/, then run tools/check_email.py")
