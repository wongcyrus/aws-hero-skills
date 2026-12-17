# AWS Builder Center Markdown, Visual & Browser Reference

Load this reference when formatting Markdown for `builder.aws.com`, designing
`1200×630` covers and architecture diagrams, redacting screenshots, or
verifying Preview rendering in the browser.

## 1. Supported AWS Builder Center Markdown

Verified against AWS Builder Center's editor cheatsheet and live Preview
rendering:

| Feature | Exact Syntax | Notes |
| :--- | :--- | :--- |
| Headings | `## Heading 2`, `### Heading 3` | Do NOT put `# Heading 1` in body; use the Title field |
| Blockquote | `> **Series:** Part 1 of 2 ...` | Preferred for series banners (cleaner than nested `*... **...** ...*`) |
| Emphasis | `**bold**`, `*italics*`, `~~strike~~` | Avoid two single `~` on one line; use `≈` for approximations |
| Inline & fenced code | `` `code` `` and ```` ```bash ... ``` ```` | Use standard language tags (`bash`, `json`, `typescript`, `python`) |
| Lists | `- item` and `1. item` | Leave a blank line before/after lists for strict MDX parsers |
| Links | `[link text](https://...)` | Always use full `https://` URLs; relative `.md` links 404 |
| Images | `![alt text](https://prod-assets.cosmic.aws.dev/...)` | Must be uploaded through Builder Center's uploader (`raw.githubusercontent.com` returns `422 INVALID_ASSET_DOMAIN`) |
| Horizontal rule | `---` | Blank line above and below |
| Tables | `\| header \| ... \|` + `\| - \| - \|` | Plain `\| - \| - \|` divider avoids colon alignment quirks |
| Tabs (MDX) | `<SimpleTabs>` + `<SimpleTab name="Tab 1">` | Blank line inside `<SimpleTab>` tags around Markdown/code blocks |
| Video / Social embed | `<Youtube id="..." />` | Supports YouTube, X, and Twitch embeds |
| Diagrams | ```` ```mermaid ```` (`graph TD`, etc.) | Renders as native interactive SVG in Preview and live articles |

### `<SimpleTabs>` Example (Tested Live on Builder Center)

```markdown
<SimpleTabs>

<SimpleTab name="Quick Setup CLI">

```bash
AWS_PROFILE=your-profile npm run deploy:mailbox -- example.edu --mode both
```

</SimpleTab>

<SimpleTab name="Advanced CDK Deploy">

```bash
npx cdk deploy StudentMailbox -c config=mailbox.config.json -c mode=both
```

</SimpleTab>

</SimpleTabs>
```

### Native `mermaid` Example (Tested Live on Builder Center)

```markdown
```mermaid
graph TD
  A[Sanitized Input] --> B{Bedrock Guardrail}
  B -->|Blocked| C[Fixed Refusal · 0 LLM Tokens]
  B -->|Allowed| D[Strands Agent + Tools]
```
```

## 2. Cover Image & Diagram Standards

### Cover Images (`1200×630` JPG)

- **Target dimensions:** Exactly **`1200×630`** (`1.905:1` ratio) for AWS
  Builder Center feed cards and Open Graph previews.
- **Visual hierarchy:**
  - Deep dark AWS slate/obsidian background (`#090C12` → `#121926`) with subtle
    blueprint grid and glowing AWS service icons or flow on the right.
  - Bold white sans-serif title on the upper-left (3 concise lines max), subtle
    service subtitle beneath, and a vertical accent bar on the far left.
  - Reserve clean empty corners when generating the base artwork so official
    logos (such as the **AWS AI Hero** SVG badge or official AWS product marks)
    can be composited pixel-accurately afterwards.
- **Dynamic Pillow Pill/Badge Sizing:** Always measure text width using
  `draw.textbbox((0, 0), text, font=font)` instead of hardcoding rectangle
  widths, so glyphs never touch borders across fonts:

```python
from PIL import Image, ImageDraw, ImageFont

# Crop 16:9 base cleanly to exact 1200x630
target_w, target_h = 1200, 630
bw, bh = base.size
new_h = int(round(bw / (target_w / target_h)))
top = max(0, (bh - new_h) // 2)
canvas = base.crop((0, top, bw, top + new_h)).resize((target_w, target_h), Image.Resampling.LANCZOS)

# Dynamic pill measurement (prevents right-edge text clipping)
draw = ImageDraw.Draw(canvas)
b1 = draw.textbbox((0, 0), title, font=f_title)
b2 = draw.textbbox((0, 0), subtitle, font=f_sub)
box_w = max(b1[2] - b1[0], b2[2] - b2[0]) + pad_x * 2
```

### Technical Diagrams (`16:9` White Background)

- Use crisp white background, AWS Squid Ink (`#232F3E`) titles, pastel zone
  boxes with clear colored borders, and directional arrows with concise labels.
- Always inspect generated diagrams with `read_file` to verify:
  - Every arrowhead points in the true data-flow direction.
  - Zero typos, clipped labels, or overlapping boxes.
  - Zero private domains, personal emails, or real AWS account IDs.

### Screenshot PII Redaction Checklist

Before saving any live UI, terminal, or email client screenshot into `docs/images/`:
- [ ] Replace or cover real email addresses, custom private domains, and live
  account/alias identifiers with opaque boxes matching the exact UI background
  color (e.g. `#1E1E1E` for dark Outlook, `#FFFFFF` for light portals).
- [ ] Check sidebar/list previews, notification banners, browser URL bars, and
  footer URLs—not just the main content pane.
- [ ] Visually re-read the redacted PNG via `read_file` at full clarity.

## 3. Zero-Free-Tier Cost Table Pattern

AWS Free Tier expires or is shared across AWS Organizations accounts. Always:
1. State **"Assuming ZERO AWS Free Tier"** and the Region (`us-east-1`) +
   concrete workload assumptions (requests, emails, tokens).
2. Show **Fixed baseline (at zero traffic)** as its own row so readers see the
   idle floor separately from variable pay-as-you-go spend.
3. Include often-forgotten fixed items (AWS KMS `$1.00/key`, Route 53
   `$0.50/zone`, AWS WAF WebACL + rules, Secrets Manager `$0.40/secret`,
   CloudWatch Alarms `$0.10/alarm`).

## 4. Browser Preview Verification Checks

When the `/browser` subagent finishes uploading cover + inline images into a
Builder Center draft, verify these items on the **Preview** page before
returning links to the user:

1. **Autosave status:** Confirm `PATCH /cs/v2/articles` returns HTTP `200` and
   the UI shows *"Saved to your drafts"* (no `422 INVALID_ASSET_DOMAIN`).
2. **All images loaded:** Every `<img>` in the article preview has
   `img.complete === true && img.naturalWidth > 0` and uses
   `prod-assets.cosmic.aws.dev`.
3. **Interactive components:** `<SimpleTabs>` buttons switch panes cleanly;
   every `mermaid` code block renders an `<svg>` without error banners.
4. **Cross-link check after publishing a series:** Verify **0** remaining links
   to local `.md` or GitHub draft blog paths—every Part 1 ↔ Part 2 link points
   to `https://builder.aws.com/content/<id>/<slug>`.
