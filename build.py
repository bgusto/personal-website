#!/usr/bin/env python3
"""Render content.md into index.html."""

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "content.md"
OUT = ROOT / "index.html"


def parse_front_matter(text: str) -> tuple[dict, str]:
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError("content.md must start with --- front matter ---")

    raw_meta, body = match.group(1), match.group(2)
    meta: dict = {"links": []}
    in_links = False

    for line in raw_meta.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if in_links and line.startswith((" ", "\t")) and stripped.startswith("- "):
            item = stripped[2:].strip()
            if ":" in item:
                label, url = item.split(":", 1)
                meta["links"].append((label.strip(), url.strip()))
            continue
        in_links = False
        if ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if key == "links":
                in_links = True
            else:
                meta[key] = val

    return meta, body


def render_inline(text: str) -> str:
    escaped = html.escape(text, quote=False)

    # [label](url)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        escaped,
    )
    # **bold**
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    # *italic*
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    # `code`
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return escaped


def render_markdown(body: str) -> str:
    # Strip HTML comments
    body = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
    blocks = re.split(r"\n\s*\n", body.strip())
    parts: list[str] = []

    for block in blocks:
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        if len(lines) == 1 and lines[0].startswith("### "):
            parts.append(f"      <h3>{render_inline(lines[0][4:].strip())}</h3>")
        elif len(lines) == 1 and lines[0].startswith("## "):
            parts.append(f"      <h2>{render_inline(lines[0][3:].strip())}</h2>")
        elif all(re.match(r"^[-*]\s+", line) for line in lines):
            items = "\n".join(
                f"        <li>{render_inline(re.sub(r'^[-*]\s+', '', line))}</li>"
                for line in lines
            )
            parts.append(f"      <ul>\n{items}\n      </ul>")
        else:
            joined = " ".join(line.strip() for line in lines)
            parts.append(f"      <p>{render_inline(joined)}</p>")

    return "\n".join(parts)


def build() -> None:
    meta, body = parse_front_matter(SRC.read_text(encoding="utf-8"))

    name = html.escape(meta.get("name", "Brandon Gusto"))
    title = html.escape(meta.get("title", name.split(",")[0]))
    role = html.escape(meta.get("role", ""))
    description = html.escape(meta.get("description", ""), quote=True)
    portrait = html.escape(meta.get("portrait", ""), quote=True)
    updated = html.escape(meta.get("updated", ""))

    portrait_html = (
        f'      <img class="portrait" src="{portrait}" alt="{title}" width="120" height="150">\n'
        if portrait
        else ""
    )

    icons = {
        "email": (
            '<svg class="icon" viewBox="0 0 24 24" width="16" height="16" '
            'aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="2" y="4" width="20" height="16" rx="2"/>'
            '<path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>'
        ),
        "arkaic": (
            '<svg class="icon" viewBox="0 0 191 191" width="16" height="16" '
            'aria-hidden="true" fill="currentColor">'
            '<path d="M168.394 33.8199C182.48 50.4567 190.973 71.9803 190.973 95.4864'
            'C190.973 148.222 148.222 190.973 95.4864 190.973C70.9267 190.973 48.5339 '
            '181.699 31.615 166.464H48.0128C75.8968 166.464 101.623 151.481 115.385 '
            '127.232L168.394 33.8199Z"/>'
            '<path d="M94.108 115.158C84.6912 131.751 67.0889 142.003 48.0128 142.003'
            'H12.0742C8.44135 135.502 5.54727 128.532 3.50356 121.208H35.6961C58.0864 '
            '121.208 79.7249 115.96 99.1112 106.342L94.108 115.158Z"/>'
            '<path d="M95.4864 0C115.676 0 134.403 6.26601 149.827 16.9594L138.534 '
            '36.8576C117.53 73.8705 78.254 96.7432 35.6961 96.7436H0.00957257C0.00418775 '
            '96.3257 0 95.9056 0 95.4864C0.000227663 42.7508 42.7508 0.000227677 '
            '95.4864 0Z"/></svg>'
        ),
        "x": (
            '<svg class="icon" viewBox="0 0 24 24" width="14" height="14" '
            'aria-hidden="true" fill="currentColor">'
            '<path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817'
            'L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 '
            '17.52h1.833L7.084 4.126H5.117z"/></svg>'
        ),
        "linkedin": (
            '<svg class="icon" viewBox="0 0 24 24" width="15" height="15" '
            'aria-hidden="true" fill="currentColor">'
            '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037'
            '-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046'
            'c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286z'
            'M5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065z'
            'm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729'
            'v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729'
            'C24 .774 23.2 0 22.222 0h.003z"/></svg>'
        ),
        "github": (
            '<svg class="icon" viewBox="0 0 24 24" width="16" height="16" '
            'aria-hidden="true" fill="currentColor">'
            '<path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385'
            '.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61'
            '-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729'
            ' 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776'
            '.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22'
            '-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405'
            ' 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873'
            '.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81'
            ' 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092'
            ' 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>'
        ),
    }

    link_items = []
    for label, url in meta["links"]:
        safe_url = html.escape(url, quote=True)
        safe_label = html.escape(label, quote=True)
        svg = icons.get(label.lower())
        if svg:
            link_items.append(
                f'      <li><a class="link-icon" href="{safe_url}" aria-label="{safe_label}" title="{safe_label}">{svg}</a></li>'
            )
        else:
            link_items.append(
                f'      <li><a href="{safe_url}">{html.escape(label)}</a></li>'
            )
    links_html = "\n".join(link_items)

    body_html = render_markdown(body)
    updated_html = f"\n      <span>Updated {updated}</span>" if updated else ""

    document = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#1E1D1A">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <main>
    <header class="site-header">
{portrait_html}      <div class="identity">
        <h1>{name}</h1>
        <p class="role">{role}</p>
        <ul class="links" aria-label="Links">
{links_html}
        </ul>
      </div>
    </header>

    <section class="bio" aria-label="About">
{body_html}
    </section>

    <footer class="site-footer">
      <span>&copy; 2026 {title}</span>{updated_html}
    </footer>
  </main>
</body>
</html>
"""
    OUT.write_text(document, encoding="utf-8")


if __name__ == "__main__":
    build()
