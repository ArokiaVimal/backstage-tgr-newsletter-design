# TGR Newsletter - Zoho Backstage ("The Green Room Newsletter")

This project turns each month's newsletter content into a finished, email-safe HTML file using one fixed design.
You (Claude Code) are the "designer": **never redesign - fill the template**. The design came from the approved Figma file
(April 2026 issue); `issues/2026-04-april/` is the worked example of a finished issue.

**Previewing the design:** `template/preview/index.html` is the template rendered with the original PDF/Figma content (`template/sample-content.json`)
and the real April images. `template/sample-content.json` is also the reference list of every `{{TOKEN}}`. If you change the template or the sample
content, regenerate the preview with `python3 tools/build_preview.py` and commit it. Never ship preview files as an issue.

Read `docs/LESSONS-LEARNED.md` before building. These are the bugs and rules learned the hard way:

@docs/LESSONS-LEARNED.md

## What the user will give you

Any of: pasted text, a `.docx` / `.pdf` / `.md` / Google Doc export (read it with `python3 tools/extract_text.py <file>` for .docx), images, and links.
Content format is described in `content/CONTENT-TEMPLATE.md`; a real example is `issues/2026-04-april/content.md`.
If something essential is missing, **do not stop** - build with placeholders (`href="#"`, placeholder images) and list exactly what is still needed at the end.
Ask a question only when you cannot proceed (e.g. no headline at all, or the month is unknown).

## Procedure (follow in order)

1. **Read the content** and map it to blocks (table below). Keep the author's words verbatim.
2. **Create the issue folder**: `python3 tools/new_issue.py YYYY-MM-monthname` (e.g. `2026-05-may`). This copies the template and static assets to `issues/<issue>/`.
3. **Fill the tokens** in `issues/<issue>/newsletter.html` - every `{{TOKEN}}`. Repeat/remove blocks as needed (see "Blocks"). Also set `<title>` (`The Green Room Newsletter | Month Year`) and the preheader.
4. **Prepare images** with `python3 tools/prepare_images.py <article|ebook|video|hero> <in> <out>` (needs `pip3 install pillow`). Replace the placeholder images in `issues/<issue>/assets/`. Apply the image lessons (solid backgrounds, 2x sizes, alt text).
5. **Lint**: `python3 tools/check_email.py issues/<issue>/newsletter.html` - fix every ERROR; explain every remaining WARN (placeholder links are expected until the user supplies URLs).
6. **Preview and verify** (serve the issue folder with `python3 -m http.server <unused port>`):
   desktop (~640 px), phone 320 px (no horizontal overflow, all images load), dark mode (emulate `prefers-color-scheme: dark`), and light again. Look at the screenshots - do not assume.
7. **Check links** with `curl -sL -o /dev/null -w "%{http_code} %{url_effective}\n" <url>` for every real URL.
8. **Commit** to git in this repo (one commit for the issue, more for later edits). If git cannot detect an identity, pass it for that commit only with `git -c user.name=... -c user.email=... commit` - never change the user's git config.
9. **Report briefly**: what was built, the folder, what is still placeholder (links/images), 3 subject-line options and the preheader chosen, and any copy you changed or flagged. State plainly what was **not** tested (real Outlook/Gmail/Apple Mail).

For later edits ("change this line", "swap that image"): edit the issue's `newsletter.html`, re-run lint + preview, commit. If the user says "revert", use `git revert`.

## Blocks (template: `template/tgr-newsletter-template.html`, markers are HTML comments `====== BLOCK: NAME ======`)

| Block | Required? | Tokens / assets | Notes |
|---|---|---|---|
| `HERO` | yes | `{{MONTH_YEAR}}`, `{{HEADLINE}}` | Default is the live-text hero (logos bar image + orange month pill + Georgia headline). If the user supplies a designer hero image, replace the whole block with the snippet below. |
| `INTRO` | yes | `{{GREETING}}`, `{{PARAGRAPH_n}}` | Greeting is a serif bold line ("Hi There,"). Duplicate/remove the repeatable `INTRO-PARAGRAPH` block so there is exactly one per source paragraph (renumber tokens). Bold inside a paragraph = `<strong>`. |
| `VIDEO-CARD` | optional | `{{VIDEO_HEADING}}`, `{{VIDEO_URL}}`, `{{VIDEO_IMAGE_ALT}}`, `assets/video-thumbnail.jpg` | Orange card with a clickable thumbnail (play button is baked in by `prepare_images.py video`). Remove the **whole block, including its dashed divider**, if there is no video. |
| `ARTICLES-SECTION` | yes (if any articles/ebook) | `{{SECTION_HEADING}}` (default "From the event floor") | Peach section with rounded top. Contains the article cards, then the ebook card. |
| `ARTICLE-CARD` | repeatable | `{{ARTICLE_n_URL}}`, `_IMAGE_ALT`, `_TEXT`, `_LINK_TEXT`, `assets/article-n.jpg` | One white card = image + paragraph + bold blue link. Copy the block for more articles (n = 3, 4 ...); delete for fewer. The image and the link point to the same URL. |
| `EBOOK-CARD` | optional | `{{EBOOK_HEADING}}`, `{{EBOOK_BODY}}`, `{{EBOOK_BUTTON_TEXT}}`, `{{EBOOK_URL}}`, `{{EBOOK_IMAGE_ALT}}`, `assets/ebook-image.jpg`, `assets/pill-ebook.png` (fixed "EBOOK" pill) | Remove the whole block (divider included) if there is no ebook/resource. Update the VML button `width` to fit the button text (about 8.5 px per character + 56). The pill says "EBOOK" - for another resource type ask for a new pill image rather than reusing it wrongly. |
| `LOGO-COMPARISON-ROW` | optional (inside EBOOK-CARD) | `{{LOGO_LEFT_ALT}}`, `{{LOGO_RIGHT_ALT}}`, `assets/logo-left.png`, `assets/logo-right.png` | "A vs. B" logo boxes (export as PNG with rounded white box). `assets/logo-backstage.png` is the ready-made Backstage box. Remove the row if the ebook is not a comparison. |
| `CLOSING` | yes | `{{CLOSING_PARAGRAPH}}`, `{{SIGNOFF_LINE}}`, `{{SIGNOFF_NAME}}` | Blue section ending with the white Backstage logo. |
| `FOOTER` | fixed | `{{COPYRIGHT_YEAR}}` only | Social links, address, unsubscribe/view-in-browser merge tags and legal links. **Do not edit anything else.** |

Designer hero snippet (replace the `HERO` block; export 1400 x ~992 px JPG as `assets/hero.jpg`; the alt must repeat the headline):

```html
  <tr>
    <td style="background-color:#191fd8; padding:0; font-size:0; line-height:0;">
      <img src="assets/hero.jpg" width="600" alt="Zoho Backstage. The Green Room Newsletter, Month Year. Headline here" style="display:block; width:100%; max-width:600px; height:auto; border:0;">
    </td>
  </tr>
```

## Image specs (retina = 2x of display size)

| Slot | File | Size to export | Display |
|---|---|---|---|
| Hero (designer) | `hero.jpg` | 1400 x ~992 | 600 wide |
| Video thumbnail | `video-thumbnail.jpg` | 923 x 513 (+ play button) | 444 wide |
| Article image | `article-n.jpg` | 950 x 398 | 436 wide |
| Ebook image | `ebook-image.jpg` | 948 x 398 | 436 wide |
| Compared logos | `logo-left.png`, `logo-right.png` | ~334 x 136 PNG (rounded white box, transparent corners) | ~143-150 wide |
| Static (do not change) | `hero-top-bar.png`, `logo-backstage-white.png`, `icon-calendar.png`, `pill-ebook.png`, social icons | - | - |

## Hard rules

* Do not change fonts, colours, spacing, section order, footer, merge tags or the dark-mode classes. Do not add new sections or components - if the content needs one, tell the user and suggest the closest existing block.
* Email-safe only: tables, inline CSS, no JS/SVG/gradients/flex/grid, pixel `width` on every image, `alt` on every image, bulletproof VML buttons. The lint enforces most of this.
* Brand colours: blue `#191fd8`, orange `#ff7506`, peach `#ffe7d8`, link blue `#0423d2`. Body text 16px/24px Arial, pure black on white.
* Never invent copy, numbers, dates or URLs. Do not append tracking parameters unless asked (never to `live.zoho.in` links). Query string goes before `#anchor`.
* Dark mode: only the white areas change; do not add `dm-*` classes inside the peach, orange or blue blocks.
* Do not delete previous issues or the template.

## Sending (for the user's reference - tell them if asked)

Images must be public URLs: either upload `issues/<issue>/assets/*` to the image host and run `python3 tools/publish_urls.py issues/<issue>/newsletter.html --base-url https://<host>/<path>/ -o issues/<issue>/newsletter.send.html`, or paste the HTML into the sending tool (e.g. Zoho Campaigns) and let it upload the images. Always send test emails (Gmail, Apple Mail, Outlook, Zoho Mail; light and dark) before the real send.

## Cheat sheet

```bash
python3 tools/new_issue.py 2026-05-may
python3 tools/prepare_images.py article  ~/Downloads/photo.jpg issues/2026-05-may/assets/article-1.jpg
python3 tools/prepare_images.py video    ~/Downloads/frame.jpg issues/2026-05-may/assets/video-thumbnail.jpg
python3 tools/check_email.py issues/2026-05-may/newsletter.html
python3 tools/build_preview.py                                 # re-render template/preview/ (PDF content)
cd issues/2026-05-may && python3 -m http.server 8830      # preview at http://localhost:8830/newsletter.html
```
