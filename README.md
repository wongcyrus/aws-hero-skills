# AWS Hero Agent Skills

Reusable, battle-tested AI agent skills following the open **Agent Skills** format (`skills/<name>/SKILL.md`) and native **Antigravity Plugin** format (`plugin.json`). Works across **Antigravity (`agy`)**, **Claude Code**, **Kiro**, **Cursor**, **Codex**, and **Gemini CLI**.

## Quick Install

### Universal Agent Skills CLI (`skills.sh`)

Install into Antigravity, Claude Code, Kiro, Cursor, Codex, or Gemini CLI with a single command:

```bash
npx skills add wongcyrus/aws-hero-skills
```

### Antigravity Native Plugin

```bash
agy plugin install https://github.com/wongcyrus/aws-hero-skills
```

### Per-Project Team Sharing

Copy any skill directory into your repository's `.agents/skills/` folder so collaborators pick it up automatically on `git clone`:

```bash
mkdir -p .agents/skills
cp -R path/to/aws-hero-skills/skills/aws-builder-center-blog .agents/skills/
```

---

## Available Skills

| Skill | Description | Included Tools |
| :--- | :--- | :--- |
| **[`aws-builder-center-blog`](./skills/aws-builder-center-blog/SKILL.md)** | End-to-end authoring, `1200×630` AWS cover & badge compositing, screenshot PII redaction, Builder Center Markdown validation (`<SimpleTabs>`, `mermaid`, avoiding `HTTP 422 INVALID_ASSET_DOMAIN`), `/browser` draft creation & image uploading, and zero-broken-link multi-part series publishing on `builder.aws.com`. | [Markdown & Visual Guide](./skills/aws-builder-center-blog/references/markdown-and-visual-guide.md), [`lint_builder_center_md.py`](./skills/aws-builder-center-blog/scripts/lint_builder_center_md.py) |

---

## Using the Bundled Builder Center Markdown Linter

Run the zero-dependency Python 3 linter before drafting or publishing any AWS Builder Center post:

```bash
python3 skills/aws-builder-center-blog/scripts/lint_builder_center_md.py \
  path/to/post.md \
  --forbid-regex 'private-domain\.example|123456789012'
```

Use `--allow-external-images` while drafting locally inside a GitHub repo to downgrade external image host errors to reminders (Builder Center requires uploading images via its editor to `prod-assets.cosmic.aws.dev`).

## Repository Structure

```text
aws-hero-skills/
├── README.md
├── LICENSE
├── plugin.json
├── .github/workflows/validate-skills.yml
└── skills/
    └── aws-builder-center-blog/
        ├── SKILL.md
        ├── references/
        │   └── markdown-and-visual-guide.md
        └── scripts/
            └── lint_builder_center_md.py
```

## Contributing

1. Add new skills under `skills/<kebab-case-name>/SKILL.md` with valid YAML frontmatter (`name`, `description`, `version`).
2. Keep main `SKILL.md` concise; place bulky guides in `references/` and executable validators in `scripts/`.
3. Never commit personal emails, private domains, credentials, or real AWS account IDs.
4. Open a pull request—GitHub Actions automatically validates every skill's frontmatter, relative links, and Python script syntax.

## License

MIT — see [LICENSE](./LICENSE).
