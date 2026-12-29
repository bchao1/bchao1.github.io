# Writing blog posts and project write-ups

Posts are plain Markdown rendered client-side by `assets/post.js` and `assets/post.css`. There is no build step: push `post.md` and the page renders it.

See **[blog/TEMPLATE.md](blog/TEMPLATE.md)** for the full unified blog post template, frontmatter contract, typography, and `blog-figures` rules.

## Quick start

1. Copy `blog/_template/` to `blog/<short-name>/` (or `projects/<short-name>/` for a project).
2. Edit `post.md` (keep YAML frontmatter with `title`, `subtitle`, `author`, `date`).
3. Put transparent 900px-wide SVG figures and media in `figures/`.
4. Preview locally:
   ```bash
   python3 -m http.server
   ```
   Open `http://localhost:8000/blog/<short-name>/`.
5. Run `python3 blog/sync.py --rebuild-html` to populate SEO metadata and static crawlable HTML in `blog/<short-name>/index.html`, then add an entry to `blog/index.html` and `blog/feed.xml` (and `sitemap.xml`).
