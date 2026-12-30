#!/usr/bin/env python3
"""Sync blog posts and figures from their project repos into bchao1.github.io/blog/<slug>/,
and render SEO-complete, static-crawlable index.html shells from each post's post.md.

Usage:
    python3 blog/sync.py                       # sync all registered posts + rebuild HTML
    python3 blog/sync.py how-much-should-an-llm-draw
    python3 blog/sync.py --rebuild-html        # rebuild index.html for local blog/<slug>/post.md
    python3 blog/sync.py --check               # check whether any post is out of sync
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import struct
import sys
from datetime import datetime
from pathlib import Path

BLOG_ROOT = Path(__file__).resolve().parent
SITE_URL = "https://bchao1.github.io"
BLOG_URL = f"{SITE_URL}/blog/"

# Same markup as X_HANDLE and FOLLOW_BOX in assets/post.js. The logo comes from assets/post.css.
X_URL = "https://x.com/BrianCChao"
X_HANDLE = f'<a class="x-handle" href="{X_URL}" rel="me">@BrianCChao</a>'
FOLLOW_BOX = (
    '        <aside class="follow-box"><span>I share new posts and research on X.</span>'
    f'<a class="x-follow" href="{X_URL}" rel="me">Follow @BrianCChao</a></aside>'
)
BACK_MATTER = re.compile(r"\s*<h[2-4]>(Citation|Notes &amp; References|Sources|References)\b")

POSTS = [
    {
        "slug": "how-much-should-an-llm-draw",
        "src_md": Path("/home/bchao/visual_coding/blog/posts/01-how-much-should-an-llm-draw.md"),
        "src_assets": Path("/home/bchao/visual_coding/blog/assets"),
        "asset_prefix": "../assets/",
        "author": "Brian Chao",
    },
]


def ensure_author(md: str, author: str) -> str:
    if not md.startswith("---"):
        return md
    parts = md.split("---", 2)
    if len(parts) != 3 or "author:" in parts[1].lower():
        return md
    fm = parts[1].rstrip() + f'\nauthor: "{author}"\n'
    return f"---{fm}---{parts[2]}"


def parse_frontmatter(md: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?", md)
    if not m:
        return meta, md
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.+)$", line)
        if kv:
            meta[kv.group(1).strip().lower()] = kv.group(2).strip().strip("\"'")
    return meta, md[m.end():]


def format_date(date_str: str) -> str:
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return f"{dt.strftime('%B')} {dt.day}, {dt.year}"
    except ValueError:
        return date_str


def strip_markdown_inline(text: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"(\*\*|__|\*|_)(.*?)\1", r"\2", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def render_inline_html(text: str) -> str:
    """Minimal safe Markdown inline renderer for static crawler fallback HTML."""
    placeholders: list[str] = []

    def stash(snippet: str) -> str:
        idx = len(placeholders)
        placeholders.append(snippet)
        return f"\x00PH{idx}\x00"

    # Strip inline HTML spans/tags to plain text before escaping
    text = re.sub(r"</?span[^>]*>", "", text)
    # Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        raw_label = html.escape(m.group(1), quote=False)
        raw_label = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", raw_label)
        raw_label = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", raw_label)
        href = html.escape(m.group(2).strip(), quote=True)
        return stash(f'<a href="{href}">{raw_label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    # Inline code `...`
    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(f"<code>{html.escape(m.group(1), quote=False)}</code>"),
        text,
    )
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    for i, snippet in enumerate(placeholders):
        escaped = escaped.replace(f"\x00PH{i}\x00", snippet)
    return escaped


def render_static_article(meta: dict[str, str], body: str) -> str:
    """Build clean semantic static HTML inside <article id="post"> so crawlers
    and non-JS browsers index the full post immediately; assets/post.js replaces
    it with the KaTeX + interactive enhanced render in browsers."""
    lines = body.splitlines()
    blocks: list[str] = []
    title = meta.get("title", "")
    subtitle = meta.get("subtitle", "")
    author = meta.get("author", "Brian Chao")
    date_iso = meta.get("date", "")
    date_human = format_date(date_iso)

    # Emit header (h1, subtitle, byline)
    has_h1 = any(re.match(r"^#\s+", ln) for ln in lines[:5])
    if not has_h1 and title:
        blocks.append(f"        <h1>{html.escape(title)}</h1>")

    header_injected = False

    def header_meta_html() -> list[str]:
        out: list[str] = []
        if subtitle:
            out.append(f'        <p class="post-subtitle">{html.escape(subtitle)}</p>')
        by_parts = [html.escape(author)]
        if author == "Brian Chao":
            by_parts.append(X_HANDLE)
        if date_iso:
            if re.match(r"^\d{4}-\d{2}-\d{2}$", date_iso):
                by_parts.append(f'<time datetime="{html.escape(date_iso)}">{html.escape(date_human)}</time>')
            else:
                by_parts.append(html.escape(date_human))
        out.append('        <p class="post-byline">' + '<span class="byline-sep">&middot;</span>'.join(by_parts) + "</p>")
        return out

    if not has_h1:
        blocks.extend(header_meta_html())
        header_injected = True

    in_code = False
    in_details = False
    para: list[str] = []
    list_tag: str | None = None
    list_items: list[str] = []

    def flush_para() -> None:
        if para:
            txt = " ".join(para).strip()
            if txt:
                blocks.append(f"        <p>{render_inline_html(txt)}</p>")
            para.clear()

    def flush_list() -> None:
        nonlocal list_tag
        if list_tag and list_items:
            inner = "\n".join(f"          <li>{item}</li>" for item in list_items)
            blocks.append(f"        <{list_tag}>\n{inner}\n        </{list_tag}>")
            list_items.clear()
        list_tag = None

    def flush_all() -> None:
        flush_para()
        flush_list()

    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        i += 1

        if stripped.startswith("```"):
            flush_all()
            in_code = not in_code
            continue
        if in_code:
            continue

        if stripped.startswith("<details"):
            flush_all()
            in_details = True
            continue
        if stripped.startswith("</details>"):
            in_details = False
            continue
        if in_details:
            continue

        if not stripped:
            flush_all()
            continue

        if stripped.startswith("<!--") or stripped == "---" or stripped.startswith("|"):
            flush_all()
            continue

        # Images (skip raw image markdown; keep caption as figcaption if present)
        if re.match(r"^!\[[^\]]*\]\([^)]+\)$", stripped):
            flush_all()
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            flush_all()
            level = len(hm.group(1))
            heading_txt = render_inline_html(hm.group(2).strip())
            blocks.append(f"        <h{level}>{heading_txt}</h{level}>")
            if level == 1 and not header_injected:
                blocks.extend(header_meta_html())
                header_injected = True
            continue

        # Blockquotes
        if stripped.startswith(">"):
            flush_all()
            q = stripped.lstrip(">").strip()
            if q:
                blocks.append(f"        <blockquote><p>{render_inline_html(q)}</p></blockquote>")
            continue

        # Display math blocks
        if stripped.startswith("$$"):
            flush_all()
            continue

        # Italic caption line right after an image
        if stripped.startswith("*Figure ") and stripped.endswith("*"):
            flush_all()
            continue

        # Unordered list items
        um = re.match(r"^[-*]\s+(.+)$", stripped)
        if um:
            flush_para()
            if list_tag != "ul":
                flush_list()
                list_tag = "ul"
            list_items.append(render_inline_html(um.group(1).strip()))
            continue

        # Ordered list items
        om = re.match(r"^\d+\.\s+(.+)$", stripped)
        if om:
            flush_para()
            if list_tag != "ol":
                flush_list()
                list_tag = "ol"
            list_items.append(render_inline_html(om.group(1).strip()))
            continue

        flush_list()
        para.append(stripped)

    flush_all()
    end = next((n for n, b in enumerate(blocks) if BACK_MATTER.match(b)), len(blocks))
    blocks.insert(end, FOLLOW_BOX)
    return "\n".join(blocks)


def image_info(path: Path) -> tuple[str | None, int | None, int | None]:
    """Return (mime, width, height) for PNG/JPEG without third-party dependencies."""
    if not path.exists():
        return None, None, None
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return "image/png", w, h
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            while i < len(data) and data[i] == 0xFF:
                i += 1
            if i >= len(data):
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
                continue
            if i + 2 > len(data):
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 7 <= len(data):
                    h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                    return "image/jpeg", w, h
                break
            i += seg_len
        return "image/jpeg", None, None
    return None, None, None


def build_post_html(slug: str, md_text: str) -> str:
    meta, body = parse_frontmatter(md_text)
    title = meta.get("title")
    if not title:
        m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        title = m.group(1).strip() if m else slug.replace("-", " ").title()

    author = meta.get("author", "Brian Chao")
    date_iso = meta.get("date", "")
    description = meta.get("subtitle", "")
    if not description:
        for block in body.split("\n\n"):
            b = block.strip()
            if b and not b.startswith(("#", "!", "*", ">", "-", "`", "<")):
                description = strip_markdown_inline(b)[:220]
                break

    canonical = f"{BLOG_URL}{slug}/"
    page_title = f"{title} — {author}"

    image_rel = meta.get("image", "").strip()
    image_alt = meta.get("image_alt", "").strip() or title
    image_url = ""
    image_mime: str | None = None
    image_w: int | None = None
    image_h: int | None = None
    if image_rel:
        if image_rel.startswith(("http://", "https://")):
            image_url = image_rel
        else:
            clean_rel = image_rel.lstrip("./")
            image_url = f"{canonical}{clean_rel}"
            image_mime, image_w, image_h = image_info(BLOG_ROOT / slug / clean_rel)

    ld: dict[str, object] = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": title,
        "description": description,
        "url": canonical,
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "author": {"@type": "Person", "name": author, "url": f"{SITE_URL}/"},
        "isPartOf": {"@type": "Blog", "name": "Blog", "url": BLOG_URL},
    }
    if image_url:
        ld["image"] = image_url
    if date_iso:
        ld["datePublished"] = date_iso

    ld_json = json.dumps(ld, indent=2, ensure_ascii=False)
    ld_indented = "\n".join("      " + ln for ln in ld_json.splitlines())

    pub_meta = (
        f'    <meta property="article:published_time" content="{html.escape(date_iso, quote=True)}">\n'
        if date_iso
        else ""
    )
    og_image_lines: list[str] = []
    tw_image_lines: list[str] = []
    if image_url:
        esc_img = html.escape(image_url, quote=True)
        esc_alt = html.escape(image_alt, quote=True)
        og_image_lines.append(f'    <meta property="og:image" content="{esc_img}">')
        if image_mime:
            og_image_lines.append(f'    <meta property="og:image:type" content="{image_mime}">')
        if image_w and image_h:
            og_image_lines.append(f'    <meta property="og:image:width" content="{image_w}">')
            og_image_lines.append(f'    <meta property="og:image:height" content="{image_h}">')
        og_image_lines.append(f'    <meta property="og:image:alt" content="{esc_alt}">')
        tw_image_lines.append(f'    <meta name="twitter:image" content="{esc_img}">')
        tw_image_lines.append(f'    <meta name="twitter:image:alt" content="{esc_alt}">')
    og_image_meta = ("\n".join(og_image_lines) + "\n") if og_image_lines else ""
    tw_image_meta = ("\n" + "\n".join(tw_image_lines)) if tw_image_lines else ""
    tw_card = "summary_large_image" if image_url else "summary"
    static_article = render_static_article(meta, body)

    return f"""<!DOCTYPE HTML>
<!-- Generated from post.md by blog/sync.py. Edit post.md and run `python3 blog/sync.py --rebuild-html`. -->
<html lang="en">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{html.escape(page_title)}</title>
    <meta name="author" content="{html.escape(author, quote=True)}">
    <meta name="description" content="{html.escape(description, quote=True)}">
    <link rel="canonical" href="{html.escape(canonical, quote=True)}">
    <link rel="alternate" type="application/rss+xml" title="Blog &mdash; Brian Chao" href="{BLOG_URL}feed.xml">
    <link rel="shortcut icon" href="../../images/favicon/favicon.ico" type="image/x-icon">

    <meta property="og:type" content="article">
    <meta property="og:site_name" content="Brian Chao's Blog">
    <meta property="og:title" content="{html.escape(title, quote=True)}">
    <meta property="og:description" content="{html.escape(description, quote=True)}">
    <meta property="og:url" content="{html.escape(canonical, quote=True)}">
{og_image_meta}{pub_meta}    <meta property="article:author" content="{html.escape(author, quote=True)}">

    <meta name="twitter:card" content="{tw_card}">
    <meta name="twitter:creator" content="@BrianCChao">
    <meta name="twitter:title" content="{html.escape(title, quote=True)}">
    <meta name="twitter:description" content="{html.escape(description, quote=True)}">{tw_image_meta}

    <script type="application/ld+json">
{ld_indented}
    </script>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">
    <link rel="stylesheet" href="../../assets/post.css">
  </head>

  <body>
    <main class="post">
      <nav class="post-topbar" aria-label="Blog navigation">
        <a href="../">&larr; Blog</a>
        <a href="../../">Brian Chao&rsquo;s website &rarr;</a>
      </nav>
      <article id="post">
{static_article}
      </article>
    </main>

    <script src="https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>
    <script src="../../assets/post.js"></script>
  </body>
</html>
"""


def rebuild_local_html(slug: str, check_only: bool = False) -> bool:
    dst_dir = BLOG_ROOT / slug
    dst_md = dst_dir / "post.md"
    dst_html = dst_dir / "index.html"
    if not dst_md.exists():
        return False
    rendered_html = build_post_html(slug, dst_md.read_text())
    stale = (not dst_html.exists()) or dst_html.read_text() != rendered_html
    if stale and not check_only:
        dst_html.write_text(rendered_html)
    verb = "STALE" if check_only and stale else ("OK" if check_only else ("updated" if stale else "up-to-date"))
    print(f"[{slug}] index.html {verb}")
    return stale


def sync_post(cfg: dict, check_only: bool = False) -> tuple[bool, list[str]]:
    """Returns (had_changes_or_stale, missing_assets)."""
    slug = cfg["slug"]
    src_md: Path = cfg["src_md"]
    src_assets: Path = cfg["src_assets"]
    prefix: str = cfg["asset_prefix"]

    if not src_md.exists():
        print(f"ERROR [{slug}]: source markdown not found: {src_md}", file=sys.stderr)
        return True, [str(src_md)]

    dst_dir = BLOG_ROOT / slug
    dst_fig = dst_dir / "figures"
    dst_md = dst_dir / "post.md"
    dst_html = dst_dir / "index.html"

    text = ensure_author(src_md.read_text(), cfg["author"])
    pattern = re.escape(prefix) + r"([^\)\]\s\"']+)"
    refs = sorted(set(re.findall(pattern, text)))
    rendered_md = text.replace(prefix, "figures/")

    missing: list[str] = []
    changed = 0

    def needs_copy(src: Path, dst: Path) -> bool:
        return (not dst.exists()) or src.read_bytes() != dst.read_bytes()

    if not check_only:
        dst_fig.mkdir(parents=True, exist_ok=True)

    # 1. Referenced assets + interactive HTML sub-dependencies (copy first so HTML sees image dimensions)
    asset_count = 0
    for rel in refs:
        s = src_assets / rel
        d = dst_fig / rel
        if not s.exists():
            missing.append(rel)
            continue
        asset_count += 1
        if needs_copy(s, d):
            changed += 1
            if not check_only:
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s, d)

        if rel.endswith(".html"):
            html_txt = s.read_text(errors="ignore")
            for sr in re.findall(r"(?:src|href)=[\"']([^\"']+)[\"']", html_txt):
                if not sr.startswith(("http", "data:", "#", "/")):
                    s_sub = (src_assets / rel).parent / sr
                    d_sub = d.parent / sr
                    if s_sub.exists() and s_sub.is_file() and needs_copy(s_sub, d_sub):
                        changed += 1
                        if not check_only:
                            d_sub.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(s_sub, d_sub)

    # 2. SEO-enriched index.html
    rendered_html = build_post_html(slug, rendered_md)
    if (not dst_html.exists()) or dst_html.read_text() != rendered_html:
        changed += 1
        if not check_only:
            dst_html.write_text(rendered_html)

    # 3. Markdown prose
    if (not dst_md.exists()) or dst_md.read_text() != rendered_md:
        changed += 1
        if not check_only:
            dst_md.write_text(rendered_md)

    verb = "STALE" if check_only and changed else ("OK" if check_only else ("updated" if changed else "up-to-date"))
    detail = f" ({changed} file{'s' if changed != 1 else ''})" if changed else ""
    print(f"[{slug}] {verb}{detail} — {asset_count} assets")
    if missing:
        print(f"  MISSING assets in {src_assets}: {missing}", file=sys.stderr)
    return bool(changed), missing


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync blog posts and generate SEO-ready index.html files")
    ap.add_argument("slugs", nargs="*", help="Optional post slug(s) to sync (default: all)")
    ap.add_argument("--rebuild-html", action="store_true", help="Rebuild index.html from local blog/<slug>/post.md files")
    ap.add_argument("--check", action="store_true", help="Dry-run; exit 1 if any post is out of sync")
    args = ap.parse_args()

    if args.rebuild_html:
        local_slugs = args.slugs or sorted(
            d.name for d in BLOG_ROOT.iterdir()
            if d.is_dir() and not d.name.startswith("_") and (d / "post.md").exists()
        )
        any_stale = False
        for slug in local_slugs:
            any_stale |= rebuild_local_html(slug, check_only=args.check)
        return 1 if (args.check and any_stale) else 0

    selected = POSTS
    if args.slugs:
        want = set(args.slugs)
        selected = [p for p in POSTS if p["slug"] in want]
        unknown = want - {p["slug"] for p in selected}
        if unknown:
            print(f"Unknown post slug(s): {sorted(unknown)}. Available: {[p['slug'] for p in POSTS]}", file=sys.stderr)
            return 2

    any_stale = False
    any_missing = False
    for p in selected:
        stale, missing = sync_post(p, check_only=args.check)
        any_stale |= stale
        any_missing |= bool(missing)

    if any_missing:
        return 1
    if args.check and any_stale:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
