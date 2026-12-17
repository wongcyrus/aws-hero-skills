---
name: aws-builder-center-blog
description: >-
  Authors, formats, illustrates, validates, drafts, and publishes technical blog
  posts and multi-part series on AWS Builder Center (builder.aws.com). Covers
  AWS Builder Center supported Markdown (<SimpleTabs>, Mermaid diagrams, tables,
  YouTube embeds), avoiding HTTP 422 INVALID_ASSET_DOMAIN image errors, 1200x630
  AWS-branded cover image design and official badge compositing, screenshot PII
  redaction, Zero-Free-Tier AWS cost tables, Chrome remote debugging (/browser)
  draft creation and image uploading, and zero-broken-link multi-part series
  publishing and cross-linking. Use when asked to write, format, check, draft,
  or publish an AWS Builder Center or AWS Community blog post, design a blog
  cover, or fix Builder Center Markdown/image upload errors. Does NOT cover
  general static site generators (Hugo/Docusaurus) or AWS Amplify Hosting.
version: 1
---

# AWS Builder Center Blog Authoring & Publishing Skill

Use this skill to take a technical project from codebase to polished, verified,
published single-post or multi-part articles on **AWS Builder Center**
(`https://builder.aws.com/`). Every procedure reflects verified platform
constraints observed on `builder.aws.com` (verified December 2026).

## Critical Warnings

1. **External image URLs fail on save (`HTTP 422 INVALID_ASSET_DOMAIN`):**
   AWS Builder Center rejects external image URLs (including
   `https://raw.githubusercontent.com/...`) when saving an article
   (`PATCH /cs/v2/articles` → `422 ContentValidationException`,
   `markdownDescription: ["INVALID_ASSET_DOMAIN"]`). Every cover and inline
   image MUST be uploaded through Builder Center's image uploader so it is
   hosted on `https://prod-assets.cosmic.aws.dev/...`.
2. **Draft-first safety — NEVER publish without explicit user approval:**
   Always save as **Draft** first, verify the **Preview** page (images,
   `<SimpleTabs>`, `mermaid`, tables), and share Editor/Preview links. Only
   click **Publish** when the user explicitly asks to publish.
3. **Never bypass login, MFA, or CAPTCHA:**
   If Builder Center requires authentication, MFA, or an anti-bot challenge,
   stop immediately, keep the browser window visible, and ask the user to
   complete sign-in manually.
4. **Zero PII & Zero Secrets in text, code, and screenshots:**
   Never include real personal/institutional email addresses, private domains,
   real AWS account IDs, Hosted Zone IDs, or Guardrail/resource IDs. Use
   RFC-2606 domains (`example.edu`, `example.org`), account `111111111111`, and
   opaque screenshot redaction boxes matching the UI background.
5. **Strict 5-tag platform maximum:**
   AWS Builder Center enforces at most **5 tags** per article using its tag
   picker slugs (for example `amazon-bedrock`, `amazon-ses`, `serverless`,
   `security`, `aws-cdk`, `strands-agents`, `amazon-ergo`).
6. **MDX & GFM parser pitfalls:**
   Builder Center parses `<SimpleTabs>` and `<Youtube>` as JSX/MDX and uses
   GFM Markdown. Unescaped `<tag>` / `{expr}` outside backticks can break
   parsing, and two `~` characters on one line (such as `~$3.56 | ~$11.33`) can
   render as strikethrough. Always use `≈` instead of `~`, plain `| - | - |`
   table dividers, and run `./scripts/lint_builder_center_md.py` before pasting.

## Workflow Routing

| User Goal | Required Phase(s) | Read Reference |
| :--- | :--- | :--- |
| Write a new Builder Center blog or split a long post into a 2-part series | Phases 1 → 2 → 3 | [markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md) |
| Check/fix existing Markdown for Builder Center compatibility | Phase 3 (`lint_builder_center_md.py`) | [markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md) |
| Create `1200×630` covers, AWS diagrams, or redact live screenshots | Phase 2 | [markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md) |
| Upload images & save Drafts in Builder Center via `/browser` | Phase 4 | [markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md) |
| Publish a multi-part series with live cross-links & sync GitHub | Phase 5 | — |

## End-to-End Workflow

### Phase 1 — Structure & Series Split

1. **Decide single post vs. 2-part series:**
   - Keep a single post if total length is ~1,200–2,200 words and covers one clear
     arc.
   - Split into **Part 1 + Part 2** when the post exceeds ~2,500 words or spans
     two distinct themes (for example, *Part 1: Core Serverless Architecture &
     Security* and *Part 2: GenAI / Agents / Guardrails & Cost Optimization*).
2. **Design for real reader questions:**
   - Lead with the real problem and why naive alternatives fail (for example,
     why centralized SSO or free-tier assumptions break in practice).
   - Ground claims in real measured metrics (latency, token counts, actual
     errors encountered and fixed) and cite official AWS inspiration blogs and
     documentation.
   - Present **Zero-AWS-Free-Tier** monthly cost tables separating **fixed
     zero-traffic baseline** from **pilot usage total**.
3. **Separate Builder Center header fields from body Markdown:**
   - **Title**, **Cover Image**, and **Tags (≤5)** belong in Builder Center's
     dedicated header fields—not duplicated inside the Markdown body.
   - Start the Markdown body with a clean `> **Series:** ...` blockquote (for
     series posts) and `## Heading` sections.

### Phase 2 — Visual Assets, Covers & Screenshot Redaction

Read [markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md)
for exact dimensions, color tokens, and Pillow compositing snippets.

- [ ] Generate one distinct **`1200×630`** cover image per article (`1.905:1`
  ratio for Builder Center social cards and feeds).
- [ ] Composite official logos/badges (such as AWS AI Hero SVG or official AWS
  product brand marks) pixel-accurately via Python Pillow rather than asking an
  image model to hallucinate logos; measure badge/pill padding dynamically with
  `ImageDraw.textbbox()`.
- [ ] Produce clean white-background AWS-style architecture & agent-design
  diagrams (`16:9`, legible sans-serif labels, zero overlapping arrows).
- [ ] For any live UI/email screenshots, redact every private domain, email
  address, account ID, and live alias with opaque background-matched boxes.
- [ ] **Visually inspect every single image** (`read_file` on the PNG/JPG) to
  confirm crisp text, clean margins, proper arrow directions, and zero PII
  leaks before saving or uploading.

### Phase 3 — Format & Validate Builder Center Markdown

1. Format using only Builder Center supported Markdown features (see
   [markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md)):
   - Headings `##` / `###`, blockquotes `> `, bold/italics, inline code, fenced
     code blocks, plain `| - | - |` tables, `<SimpleTabs>` / `<SimpleTab>`,
     `<Youtube id="..." />`, and native ```` ```mermaid ```` diagrams.
   - Use `≈` instead of `~` to avoid GFM single-tilde strikethrough traps.
   - Keep all external doc/repo links as full `https://` URLs (never relative
     `costs.md` paths).
2. Run the bundled validator (`./scripts/lint_builder_center_md.py` inside the
   installed skill directory, e.g. `~/.agents/skills/aws-builder-center-blog/scripts/lint_builder_center_md.py`) on every article:

```bash
python3 ./scripts/lint_builder_center_md.py \
  docs/blog-part1.md docs/blog-part2.md \
  --forbid-regex 'my-private-domain|123456789012'
```

Fix every `ERROR` (and review every `WARN`) before opening the browser.

### Phase 4 — Create & Verify Drafts in AWS Builder Center (`/browser`)

Prerequisites:
- `/browser` subagent enabled (`chrome_devtools` MCP).
- User's Google Chrome running with remote debugging enabled at
  `chrome://inspect/#remote-debugging` and signed into
  `https://builder.aws.com/`.

Checklist per article:

- [ ] Open `https://builder.aws.com/` and start a new article (or open existing
  draft). If a login/MFA/CAPTCHA screen appears, stop and ask the user to sign
  in.
- [ ] Set **Title**, upload the local `1200×630` **Cover Image**, and select up
  to **5 Tags** in the tag picker.
- [ ] Paste the Markdown body starting from `> **Series:**` or the first
  paragraph (omitting top `# H1`, cover line, and raw `Tags:` line).
- [ ] Upload **every** inline image via the editor's **Insert image** uploader
  so all `![alt](...)` URLs point to `https://prod-assets.cosmic.aws.dev/...`
  (preserving descriptive alt text).
- [ ] Confirm autosave succeeds (`HTTP 200` / *"Saved to your drafts"* — no
  `422 INVALID_ASSET_DOMAIN`).
- [ ] Open the **Preview** tab/URL and verify:
  - Cover image and every inline image report `complete === true` with full
    natural dimensions.
  - `<SimpleTabs>` render as clickable tabs.
  - Every ```` ```mermaid ```` block renders as a valid SVG with zero syntax
    errors.
  - Tables and code blocks render cleanly without unintended strikethrough.
- [ ] **Leave as DRAFT** and return both the Editor URL and Preview URL to the
  user.

### Phase 5 — Zero-Broken-Link Multi-Part Publishing & GitHub Sync

Execute **only after** explicit user approval to publish:

1. **Publish Part 1** first → record its live URL
   (`https://builder.aws.com/content/<id1>/<slug1>`).
2. **Edit Draft 2 (Part 2):** replace every placeholder/GitHub Part 1 link with
   the live Part 1 URL → verify save → **Publish Part 2** → record its live URL
   (`https://builder.aws.com/content/<id2>/<slug2>`).
3. **Edit & Re-publish Part 1:** replace every placeholder/GitHub Part 2 link
   with the live Part 2 URL → save and **Publish / Update** Part 1.
4. **Verify both live URLs** in the browser: confirm all images load, interactive
   tabs/Mermaid work, and **0** broken/placeholder cross-links remain.
5. **Sync back to GitHub:** update `README.md` and local `docs/` blog files
   with the live AWS Builder Center URLs, run a PII grep scan, commit through
   pre-commit hooks (never `--no-verify`), and push.

## Troubleshooting

| Symptom / Error | Layer & Cause | Fix & Verification |
| :--- | :--- | :--- |
| `PATCH /cs/v2/articles` returns `HTTP 422 ContentValidationException` (`INVALID_ASSET_DOMAIN`) | Builder Center API rejects non-AWS external image hosts (e.g. `raw.githubusercontent.com`) | Upload every inline image through Builder Center's Insert Image button so URLs use `prod-assets.cosmic.aws.dev`, then confirm autosave returns `200` |
| `Could not find DevToolsActivePort ... (ENOENT)` | `chrome_devtools` MCP cannot reach Chrome because remote debugging is off | Ask the user to open Chrome, visit `chrome://inspect/#remote-debugging`, enable remote debugging, click **Allow**, and resume the existing browser subagent |
| Text between two `~` renders crossed out in Preview | GFM single-tilde strikethrough matched two `~` on one line (e.g. `~$3.56 \| ~$11.33`) | Replace `~` with `≈` (caught automatically by `lint_builder_center_md.py`) |
| 6th tag silently ignored or rejected | Builder Center enforces a hard 5-tag maximum per post | Pick the 5 highest-signal topic slugs from Builder Center's tag picker |
| Pill/badge text touches border on generated cover | Fixed pixel rectangle too narrow for system font metrics | Measure exact glyph bounds with Pillow `draw.textbbox()` and add explicit padding; visually re-inspect via `read_file` |
| Nested `*... **...** ...*` or raw `<tag>` breaks layout | MDX/remark parser conflict with JSX or nested emphasis | Convert series lines to `> **Series:** ...` blockquotes and wrap literal `<...>` tokens in backticks |

## Security & Operational Guardrails

- **PII protection:** Scan every Markdown file and visually inspect every image
  before uploading or pushing to public GitHub. Never bypass repo pre-commit
  PII hooks.
- **Cost transparency:** Never quote AWS Free Tier prices as production costs;
  list zero-traffic fixed baseline and pay-as-you-go usage separately.
- **Human-in-the-loop publishing:** Default to Draft; treat Publish as an
  irreversible public action requiring explicit user confirmation.

## Reference Map

- [references/markdown-and-visual-guide.md](./references/markdown-and-visual-guide.md) —
  AWS Builder Center supported Markdown syntax reference, `1200×630` cover &
  Pillow badge compositing patterns, screenshot redaction checklist, and
  preview DOM verification checks.
- [scripts/lint_builder_center_md.py](./scripts/lint_builder_center_md.py) —
  Zero-dependency Python 3 linter for AWS Builder Center Markdown and PII
  checks.
