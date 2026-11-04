# TGR Newsletter - Zoho Backstage

The monthly **Green Room Newsletter** for Zoho Backstage, as a reusable, email-safe HTML design.
Give Claude Code the month's content and it builds the newsletter in this exact design.

## Quick start (for the team)

1. Install [Claude Code](https://claude.com/claude-code) and open a terminal in this folder:
   ```bash
   cd "TGR Newsletter - Zoho Backstage"
   claude
   ```
   Claude reads `CLAUDE.md` automatically - it already knows the design, the rules and the steps.
2. Optional, one-time: `pip3 install pillow` (used to size and crop images).
3. Tell Claude what to build. Examples:
   * *"Create the May 2026 newsletter from this content:"* and paste the text.
   * *"Create the June newsletter from `~/Downloads/june-content.docx`. Images are in `~/Downloads/june-images/`."*
   * *"Same as last month's layout, but without the video card."*
4. Review what Claude shows you (screenshots, the list of missing links/images), answer or send the missing pieces, and ask for changes in plain words ("make the second article link say ...", "swap the ebook image").
5. Open `issues/<month>/newsletter.html` through Claude's preview (or `python3 -m http.server` in that folder) to review.

### Just want to see the design?

Open **`template/preview/index.html`** - the template filled with the real content and images from the original design (the April 2026 PDF/Figma file).
`template/preview/index-live-hero.html` shows the same content with the default live-text hero that new issues use.
```bash
cd template/preview && python3 -m http.server 8800     # then open http://localhost:8800/index.html
```

## What to prepare each month

| Needed | Notes |
|---|---|
| Month and year, headline | Shown in the hero. |
| Greeting + intro paragraphs | Bold with `**text**`. |
| Optional video card | Heading text, video link, a still image of the video. |
| 1-3 article cards | Image, 2-3 sentence blurb, link text, link URL. |
| Optional ebook / resource card | Heading, body, button text, URL, image, optional "A vs. B" logos. |
| Closing paragraph + sign-off | |
| Subject line + preheader | Or ask Claude for options. |

See `content/CONTENT-TEMPLATE.md` for the exact format, or just paste a Word/Google doc - Claude maps it.
`issues/2026-04-april/` is a finished example (`content.md` is the source text, `newsletter.html` is the result).

## Folder map

```
CLAUDE.md                  instructions Claude Code follows (do not delete)
README.md                  this file
docs/LESSONS-LEARNED.md    every email bug and rule we learned (read before changing the template)
content/CONTENT-TEMPLATE.md  how to write/paste the monthly content
template/                  the locked design: tgr-newsletter-template.html + static assets
  sample-content.json      the original PDF content; documents every {{TOKEN}}
  preview/                 ready-to-view preview of the design with the PDF content (generated)
issues/                    one folder per month  (newsletter.html + assets/ + content.md)
tools/                     new_issue.py, prepare_images.py, check_email.py, build_preview.py, publish_urls.py, extract_text.py
```

## Review checklist before sending

- [ ] Every link works and goes where intended; no `href="#"` left (the lint lists them).
- [ ] Images load, have alt text, and look sharp; no placeholder images left.
- [ ] Looks right on desktop, a phone, and in dark mode.
- [ ] Footer untouched (unsubscribe and view-in-browser merge tags intact).
- [ ] **Test emails sent** to Gmail, Apple Mail, Outlook and Zoho Mail (light and dark). Claude cannot test real mail clients.
- [ ] Images hosted (or uploaded by the sending tool) - the local `assets/` paths only work on your computer.

## Good to know

* If you open `newsletter.html` directly in Chrome while your computer is in dark mode, you will see the **dark theme** - it is intentional (only the white areas darken; brand colours stay).
* The hero is live text by default (month pill + headline) so it is easy to change each month. A designer-made hero image can replace it - ask Claude.
* Do not edit the footer: the unsubscribe / view-in-browser placeholders are filled in by the sending tool.
* Everything is version-controlled with git; ask Claude to "revert the last change" if something goes wrong.
