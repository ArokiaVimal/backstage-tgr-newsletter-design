# Lessons learned (email build rules and bug fixes)

Every item here caused a real bug or a rework while building the Zoho Sites, Backstage 4.0 and Green Room newsletters.
`tools/check_email.py` enforces the ones it can. Read this before changing the template or building an issue.

## 1. Layout and email-client compatibility

| Rule | Why (what went wrong) |
|---|---|
| Table-based layout, inline CSS, 600 px wide, system fonts only (Arial body, Georgia serif headline). | Outlook (Word engine), Gmail and Zoho Mail ignore flex/grid/floats/positioning/external CSS/custom fonts. Keep `<style>` for resets, media queries and dark mode only. |
| Wrap the 600 px table in the `<!--[if mso]>` table and keep the `<center>` + `max-width` div. | Outlook desktop ignores `max-width`; the MSO table pins it to 600. |
| Every `<img>` has a **pixel** `width` attribute plus `style="width:100%; max-width:NNNpx; height:auto"`. Never `width="100%"`. | Outlook desktop renders `width="100%"` images at their native (huge) size. Pixel attribute + max-width scales fluidly everywhere else. |
| Export photos at **2x** the display width (e.g. 950 px for a 436 px slot). | Crisp on retina screens; no `srcset` support in email. |
| Buttons are "bulletproof": a VML `<v:roundrect>` for Outlook + `<!--[if !mso]><!-->` an `<a>` with padding for everyone else. Copy the pattern from the template. | Outlook ignores padding on an inline-block `<a>`, so a plain link button shrinks to bare text. Set the VML `width` to roughly `8.5 px x characters + 56`. |
| A rounded **and** bordered table needs `border-collapse:separate !important;` inline. | The global `table { border-collapse:collapse !important }` reset makes browsers draw the border square and ignore `border-radius` (white cards looked square-bordered). Inline `!important` beats the stylesheet. |
| Side-by-side items (logo row, icon + text) use **percentage** column widths and fluid images. | Fixed-pixel rows overflowed at 320 px (the Cvent vs. Backstage logo row did). A `td width` attribute is the *content* width - padding is added on top (an icon column of "76 + 20 padding" gave a 96 px gap). |
| Outlook shows square corners for `border-radius` - that is fine; never rely on radius for meaning. | Radius is progressive enhancement. |
| Body text 16 px / 24 px for all paragraphs; do not mix 13/14/15 px body sizes. Headline/heading sizes come from the template. | Mixed sizes looked inconsistent; the team standardised on 16/24. Only tiny labels may be smaller. |
| Hidden preheader `<div>` (`display:none; max-height:0; overflow:hidden; mso-hide:all`) followed by the `&zwnj;&nbsp;` filler. | Without the filler, the first words of the body leak into the inbox preview after the preheader. |
| `<meta name="format-detection" ...>`, the `a[x-apple-data-detectors]` rule, `<body id="body">` with `u + #body a`. | iOS/Gmail auto-link dates and addresses (blue underlined) and restyle them. |
| Keep HTML under ~100 KB (the template is ~22 KB). | Gmail clips messages above ~102 KB and hides the footer/unsubscribe link behind "View entire message". |
| No gradients, SVG, video, forms, scripts. Use solid colours or images. | Outlook ignores CSS gradients; SVG is not rendered by Gmail/Outlook. |

## 2. Dark mode

| Rule | Why |
|---|---|
| Use `<meta name="color-scheme" content="light dark">` (never "light only") plus the `prefers-color-scheme: dark` block and the Outlook `[data-ogsc]/[data-ogsb]` selectors. | "light only" makes some clients ignore dark mode and others invert unpredictably. |
| **Darken only the white areas** (classes `dm-page`, `dm-surface`, `dm-t`, `dm-dash`). Brand colours - blue `#191fd8`, orange `#ff7506`, peach `#ffe7d8` - and the white article/ebook cards stay exactly as designed. Do not put `dm-*` classes inside the peach section. | The first dark theme turned the peach section brown; the team wanted the brand colours kept. |
| Opening the HTML in Chrome with the OS in dark mode **shows the dark theme** - that is not a colour bug. Test with emulation instead (see section 6). | This caused a false "colours look different" report. |
| Gmail (Android) and Outlook desktop apply their own colour inversion and ignore these styles. Always send test emails in dark mode to Apple Mail, Gmail and Outlook. | Cannot be verified locally. |
| Hero/closing logos are PNGs designed for dark backgrounds (white wordmark). Check logos on the background they will actually sit on. | A white wordmark is invisible when previewed on white - it looked missing. |

## 3. Images and assets

| Rule | Why |
|---|---|
| Never use `.svg` in the email. Rasterise to PNG (no browser/ImageMagick needed: draw the SVG on a `<canvas>` in the browser and save the blob; remove any baked black background `<rect>` first). | Gmail/Outlook do not render SVG. |
| AI-generated images (ChatGPT etc.) do **not** have real transparency - "transparent" often means a checkerboard is baked into the pixels. Ask for a **solid flat background colour** instead, then chroma-key it to the card colour. Check `hasAlpha` (`sips -g hasAlpha`) before assuming transparency. | A checkerboard cannot be cleanly removed; the weave shows through soft glows. |
| For soft-glow images with real alpha: composite onto the exact card background colour and export JPG (65-100 KB) instead of a 700 KB transparent PNG. | Same look, far lighter, no alpha needed. |
| Crop empty margins before exporting: find the content rows with an alpha/colour threshold (about 200) and keep ~15 px of breathing room. | Baked-in empty glow looked like excess padding. |
| Round corners with CSS `border-radius` on the `<img>`; do not bake corner pixels. Crop 5-6 px inside a rounded shape to avoid corner bleed. | Baked corners show as white notches in dark mode. |
| Always keep `alt` text. Decorative images use `alt=""`. Headline/hero text baked into images must also be in the alt. | Images are blocked by default in many clients. |
| Images use relative `assets/...` paths while building. Before sending, host them and rewrite to absolute URLs (`tools/publish_urls.py`) or let the sending tool upload them. | Email clients cannot load local files. |
| Keep each image under ~250 KB; the lint warns above that. | Load time and mobile data. |

## 3b. Hero choices

* **Default (live-text) hero** in the template: logos bar image + orange month pill + Georgia headline. Fully editable text, month after month, no designer needed. Hexagon shapes and the hand-drawn underline from Figma are omitted.
* **Designer hero image** (as in the April 2026 issue): replace the HERO block with the snippet in `CLAUDE.md`. Export 1400 x ~992 px, JPG. Headline text must be repeated in the `alt`.

## 4. Links and tracking

| Rule | Why |
|---|---|
| External links: `target="_blank" rel="noopener noreferrer"`. | Security + keeps readers in the inbox. |
| Never edit the merge tags `$[LI:UNSUBSCRIBE]$` / `$[LI:VIEWINBROWSER]$` and never add parameters to them. The footer legal links (Terms, Privacy) and social links are fixed. | The sending tool replaces them at send time. |
| In a URL the query string comes **before** the `#anchor`: `page.html?x=1#section`. | Anything after `#` never reaches the server, so tracking placed after it is lost. |
| A `#anchor` link only scrolls if the target page really has an element with that `id`. Check with `curl -sL URL \| grep 'id="name"'`. | The blog headings had no ids, so deep links just opened the top. |
| Do **not** append `?src=...` to Zoho Webinar links (`live.zoho.in/...`). | Zoho Webinar adds its own `src` token during the redirect; ours overwrote it and broke registration tracking. The lint blocks this. |
| No tracking parameters unless the user asks. If asked, apply one agreed parameter consistently and tell the user which links were excluded (merge tags, social links). | The team chose "no src on any link". |
| Test every link: `curl -sL -o /dev/null -w "%{http_code} %{url_effective}\n" URL`. | Catches typos and redirects that change the URL. |
| Never invent a URL. Missing link = leave `href="#"` and list it in the summary. The lint warns on every `href="#"`. | Placeholders must not be sent live by accident. |

## 5. Copy and content

* Keep the author's wording **verbatim**. Only fix obvious typos (and say so). Do not shorten or "improve" copy unless asked - when asked for shorter/simpler copy, show the result and keep the facts.
* Use HTML entities: `&rsquo;` `&mdash;` `&amp;`; bold = `<strong>`. The lint warns on straight apostrophes in visible text.
* Do not invent claims, numbers or dates. Relative wording like "Last week" becomes stale if the send slips - flag it.
* Subject line and preheader: offer 3-5 options (short subject under ~50 characters; preheader around 90 characters that adds information instead of repeating the subject). Put the chosen preheader in the file.
* If the source has footnote markers (`*`) they usually carry an availability note that may be missing from the pasted text - ask or flag.

## 6. Previewing and testing

| Rule | Why |
|---|---|
| Serve the issue folder with `python3 -m http.server <PORT>` and open `http://localhost:<PORT>/newsletter.html`. Use a **different port per project/session** and/or add `?v=2`. | A browser cached `assets/header-banner.jpg` from another newsletter on the same port and showed the wrong banner. |
| Local `file://` previews may not resolve relative image paths in some in-app browsers; always use the http server. | Images looked broken although the files were fine. |
| Check three views: desktop (~640 px), phone **320 px**, and **dark mode** (DevTools -> Rendering -> "Emulate CSS media feature prefers-color-scheme"). At 320 px run: `scrollWidth === innerWidth`, no element's `right` beyond the viewport, every image `complete && naturalWidth > 0`. | Catches overflow and broken images without a device. |
| Then run `python3 tools/check_email.py issues/<issue>/newsletter.html`. | Automated rule check. |
| You cannot test Outlook locally. Before the real send, email a test to Gmail (web + app), Apple Mail, Outlook (desktop + web), Zoho Mail - in light **and** dark. | Real client rendering is the only proof. |
| Do not claim "tested in Outlook/Gmail" unless it was actually done. | Honesty about verification. |

## 7. Dates, times and time zones (webinar blocks, if used)

* Convert time zones with the actual date's DST rules (e.g. US clocks change on the first Sunday of November). Show 3-4 popular zones, list the earliest local time first, and use `&nbsp;` inside each "9:30 AM GST" so a time never breaks across lines. Say which zones were chosen and let the user swap them.
* Keep the year off dates only if the user wrote it that way.

## 8. Tooling pitfalls

| Pitfall | Fix |
|---|---|
| `docx` (Node library) silently drops the `#fragment` of hyperlinks. | Write a marker such as `@@mobile` in the link and replace it with `#mobile` inside `word/_rels/document.xml.rels` after generating. |
| `pdftoppm`, LibreOffice, ImageMagick may be missing. | Rasterise via the browser canvas, `sips` (macOS) or Quick Look (`qlmanage -t`). `tools/extract_text.py` reads .docx without pandoc. |
| `git commit` can fail with "unable to auto-detect email". | Pass the identity for that commit only: `git -c user.name="Name" -c user.email="you@example.com" commit ...`. Never edit the user's git config. |
| Browser pane `scroll_to` can return blank screenshots on local files. | Use `find` + `scroll_to`, or scroll with JS and re-screenshot. |

## 9. Version control

* Each issue lives in its own folder and is committed to git; commit after every meaningful change with a clear message so any step can be undone (`git revert <hash>`).
* When the user says "revert", use `git revert` (keeps history) rather than deleting work.
* Never delete the previous issues or the template without being asked.
