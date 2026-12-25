#!/usr/bin/env python3
"""Sync blog posts and figures from their project repos into bchao1.github.io/blog/<slug>/.

Usage:
    sync-posts                  # sync all registered posts
    sync-posts painted-babies   # sync a single post by slug
    sync-posts --check          # check whether any post is out of sync (non-zero if stale)
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

BLOG_ROOT = Path(__file__).resolve().parent
TEMPLATE_HTML = BLOG_ROOT / "_template" / "index.html"

POSTS = [
    {
        "slug": "how-much-should-an-llm-draw",
        "src_md": Path("/home/bchao/visual_coding/blog/posts/01-how-much-should-an-llm-draw.md"),
        "src_assets": Path("/home/bchao/visual_coding/blog/assets"),
        "asset_prefix": "../assets/",
        "author": "Brian Chao",
    },
    {
        "slug": "painted-babies",
        "src_md": Path("/home/bchao/memes-and-art/projects/02-painted-babies.md"),
        "src_assets": Path("/home/bchao/memes-and-art/babies/figures"),
        "asset_prefix": "../babies/figures/",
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

    # 1. Template index.html
    if needs_copy(TEMPLATE_HTML, dst_html):
        changed += 1
        if not check_only:
            shutil.copy2(TEMPLATE_HTML, dst_html)

    # 2. Markdown prose
    if (not dst_md.exists()) or dst_md.read_text() != rendered_md:
        changed += 1
        if not check_only:
            dst_md.write_text(rendered_md)

    # 3. Referenced assets + interactive HTML sub-dependencies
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

    verb = "STALE" if check_only and changed else ("OK" if check_only else ("updated" if changed else "up-to-date"))
    detail = f" ({changed} file{'s' if changed != 1 else ''})" if changed else ""
    print(f"[{slug}] {verb}{detail} — {asset_count} assets")
    if missing:
        print(f"  MISSING assets in {src_assets}: {missing}", file=sys.stderr)
    return bool(changed), missing


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync blog posts from project repos to bchao1.github.io/blog/")
    ap.add_argument("slugs", nargs="*", help="Optional post slug(s) to sync (default: all)")
    ap.add_argument("--check", action="store_true", help="Dry-run; exit 1 if any post is out of sync")
    args = ap.parse_args()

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
