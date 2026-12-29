// Renders ./post.md into #post. Shared by every page under blog/ and projects/.
//
// Frontmatter (optional YAML at top of post.md):
//   ---
//   title: "Post Title"
//   subtitle: "One-line summary"
//   author: "Brian Chao"
//   date: "December 2026"
//   ---
//
// Figure syntax:
//   1. Image followed by an italic caption line:
//        ![Alt text](figures/fig1.svg)
//        *Figure 1: **Bold lead-in.** What to look at.*
//   2. Standalone image with caption in brackets:
//        ![Caption text](figures/a.png)
//   3. Side-by-side row:
//        ```row 1:2
//        ![Left caption](figures/a.png)
//        ![Right caption](figures/b.mp4)
//        caption: Optional caption for the whole row.
//        ```
//   4. Interactive embed:
//        <!-- [INTERACTIVE: figures/interactive/dial.html] -->

(function () {
  var VIDEO = /\.(mp4|webm|mov)$/i;

  // The X link under the title and the follow box at the end of each post. The logo comes from post.css.
  // Keep the markup in step with X_HANDLE and FOLLOW_BOX in blog/sync.py.
  var X_URL = 'https://x.com/BrianCChao';
  var X_HANDLE = '<a class="x-handle" href="' + X_URL + '" rel="me">@BrianCChao</a>';
  var FOLLOW_BOX = '<span>I share new posts and research on X.</span>' +
    '<a class="x-follow" href="' + X_URL + '" rel="me">Follow @BrianCChao</a>';

  function parseFrontmatter(md) {
    var meta = {};
    var m = md.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
    if (!m) return { meta: meta, body: md };
    m[1].split(/\r?\n/).forEach(function (line) {
      var kv = line.match(/^([A-Za-z0-9_-]+)\s*:\s*(.+)$/);
      if (kv) {
        meta[kv[1].trim().toLowerCase()] = kv[2].trim().replace(/^["']|["']$/g, '');
      }
    });
    return { meta: meta, body: md.slice(m[0].length) };
  }

  function formatDate(d) {
    if (!d) return '';
    var m = d.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (!m) return d;
    var months = ['January', 'February', 'March', 'April', 'May', 'June',
      'July', 'August', 'September', 'October', 'November', 'December'];
    var mo = months[parseInt(m[2], 10) - 1] || m[2];
    return mo + ' ' + parseInt(m[3], 10) + ', ' + m[1];
  }

  function estimateReadMinutes(body) {
    var text = body.split(/^#+\s+(?:Citation|Notes & References|Sources|References)/m)[0];
    text = text.replace(/<!--[\s\S]*?-->/g, ' ')
      .replace(/\$\$[\s\S]*?\$\$/g, ' ')
      .replace(/```[\s\S]*?```/g, ' ')
      .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')
      .replace(/\]\([^)]*\)/g, ' ')
      .replace(/<[^>]+>/g, ' ');
    var words = text.trim().split(/\s+/).filter(Boolean).length;
    return Math.max(1, Math.round(words / 238));
  }

  function media(src, alt) {
    if (VIDEO.test(src)) {
      return '<video src="' + src + '" autoplay loop muted playsinline></video>';
    }
    return '<img src="' + src + '" alt="' + alt.replace(/"/g, '&quot;') + '" loading="lazy">';
  }

  function extractFigNum(caption) {
    var m = caption.match(/^\s*(?:\*\*|__)?Figure\s+(\d+)\b/i);
    return m ? m[1] : null;
  }

  function figure(src, alt, caption, style) {
    var figNum = extractFigNum(caption || '');
    var idAttr = figNum ? ' id="fig-' + figNum + '"' : '';
    var clsAttr = style ? '' : ' class="wide-fig"';
    var styleAttr = style ? ' style="' + style + '"' : '';
    var capHtml = caption ? '<figcaption>' + marked.parseInline(caption) + '</figcaption>' : '';
    return '<figure' + idAttr + clsAttr + styleAttr + '>' + media(src, alt || caption || '') + capHtml + '</figure>';
  }

  function row(text, lang) {
    var ratios = (lang.split(/\s+/)[1] || '').split(':').map(Number).filter(function (n) { return n > 0; });
    var items = [], caption = '';
    text.split('\n').forEach(function (line) {
      var m = line.match(/^\s*!\[(.*?)\]\((.*?)\)\s*$/);
      if (m) items.push({ caption: m[1], src: m[2] });
      else if (/^\s*caption:/i.test(line)) caption = line.replace(/^\s*caption:\s*/i, '');
    });
    var cells = items.map(function (it, i) {
      return figure(it.src, it.caption, it.caption, 'flex:' + (ratios[i] || 1) + ' 1 0');
    }).join('');
    return '<div class="fig-row-wrap"><div class="fig-row">' + cells + '</div>' +
      (caption ? '<p class="fig-row-caption">' + marked.parseInline(caption) + '</p>' : '') + '</div>';
  }

  // Merge image + immediately following *Figure ...* caption line into a single HTML figure block
  function preprocessBlocks(src) {
    // Interactive embeds
    src = src.replace(/^<!--\s*\[INTERACTIVE:\s*([^\]]+)\]\s*-->$/gm, function (_, rel) {
      var href = rel.trim().replace(/^\.\.\//, '');
      return '<div class="interactive-frame"><iframe src="' + href +
        '" title="Interactive figure" loading="lazy" style="height:400px;"></iframe></div>';
    });

    // Image line followed immediately by an italic caption line (*...*)
    src = src.replace(/^!\[([^\]]*)\]\(([^)]+)\)\r?\n\*([^\n]+)\*[ \t]*$/gm, function (_, alt, href, cap) {
      return figure(href.trim(), alt.trim(), cap.trim());
    });

    return src;
  }

  marked.use({
    renderer: {
      paragraph: function (token) {
        var t = token.tokens.filter(function (x) { return !(x.type === 'text' && !x.text.trim()); });
        if (t.length === 1 && t[0].type === 'image') {
          return figure(t[0].href, t[0].text, t[0].text) + '\n';
        }
        return false;
      },
      code: function (token) {
        if (token.lang && /^row\b/.test(token.lang)) return row(token.text, token.lang);
        return false;
      },
      table: function (token) {
        var head = '<thead><tr>' + token.header.map(function (c, idx) {
          var align = token.align[idx] ? ' style="text-align:' + token.align[idx] + '"' : '';
          return '<th' + align + '>' + this.parser.parseInline(c.tokens) + '</th>';
        }, this).join('') + '</tr></thead>';
        var body = '<tbody>' + token.rows.map(function (r) {
          return '<tr>' + r.map(function (c, idx) {
            var align = token.align[idx] ? ' style="text-align:' + token.align[idx] + '"' : '';
            return '<td' + align + '>' + this.parser.parseInline(c.tokens) + '</td>';
          }, this).join('') + '</tr>';
        }, this).join('') + '</tbody>';
        return '<div class="table-wrap"><table>' + head + body + '</table></div>\n';
      }
    }
  });

  // Pull math out before Markdown runs so underscores and asterisks inside it survive.
  function protectMath(src) {
    var math = [];
    var keep = function (tex, display) {
      math.push({ tex: tex, display: display });
      return 'MATHPLACEHOLDER' + (math.length - 1) + 'X';
    };
    src = src.replace(/\$\$([\s\S]+?)\$\$/g, function (_, tex) { return keep(tex, true); });
    src = src.replace(/(^|[^\\$])\$(?!\s)([^$\n]+?)(?<!\s)\$/g, function (_, pre, tex) { return pre + keep(tex, false); });
    return { src: src, math: math };
  }

  function restoreMath(html, math) {
    return html.replace(/MATHPLACEHOLDER(\d+)X/g, function (_, i) {
      var m = math[+i];
      try { return katex.renderToString(m.tex, { displayMode: m.display, throwOnError: false }); }
      catch (e) { return m.tex; }
    });
  }

  function linkFigureRefs(container) {
    var walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT, null);
    var nodes = [];
    var node;
    while ((node = walker.nextNode())) {
      var p = node.parentElement;
      if (!p || p.closest('a, code, pre, figcaption, h1, h2, h3, h4, .katex')) continue;
      if (/\bFigures?\s+\d+/.test(node.nodeValue)) nodes.push(node);
    }
    nodes.forEach(function (n) {
      var span = document.createElement('span');
      span.innerHTML = n.nodeValue.replace(
        /\b(Figures?)\s+(\d+)([a-z]?)\b/g,
        '<a class="figref" href="#fig-$2">$1 $2$3</a>'
      );
      n.parentNode.replaceChild(span, n);
    });
  }

  var el = document.getElementById('post');
  fetch('post.md', { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
    .then(function (raw) {
      var parsed = parseFrontmatter(raw);
      var meta = parsed.meta;
      var body = parsed.body;
      var mins = estimateReadMinutes(body);

      // Math comes out first: captions become HTML in preprocessBlocks, which would escape "<" inside math.
      var p = protectMath(body);
      el.innerHTML = restoreMath(marked.parse(preprocessBlocks(p.src)), p.math);

      var h1 = el.querySelector('h1');
      if (!h1 && meta.title) {
        h1 = document.createElement('h1');
        h1.textContent = meta.title;
        el.insertBefore(h1, el.firstChild);
      }

      if (h1) {
        document.title = h1.textContent + ' — Brian Chao';

        // Insert subtitle and byline right under h1 if frontmatter is present
        var anchor = h1;
        if (meta.subtitle) {
          var sub = document.createElement('p');
          sub.className = 'post-subtitle';
          sub.textContent = meta.subtitle;
          anchor.insertAdjacentElement('afterend', sub);
          anchor = sub;
        }

        var parts = [];
        parts.push(meta.author || 'Brian Chao');
        if (parts[0] === 'Brian Chao') parts.push(X_HANDLE);
        if (meta.date) {
          var formattedDate = formatDate(meta.date);
          parts.push(/^\d{4}-\d{2}-\d{2}$/.test(meta.date)
            ? '<time datetime="' + meta.date + '">' + formattedDate + '</time>'
            : formattedDate);
        }
        parts.push(mins + ' min read');

        // Only inject byline if there isn't already a legacy italic date line right after h1
        var next = anchor.nextElementSibling;
        var hasLegacyDate = next && next.tagName === 'P' && next.children.length === 1 && next.children[0].tagName === 'EM';
        if (!hasLegacyDate || meta.date || meta.author) {
          if (hasLegacyDate && (meta.date || meta.author)) next.remove();
          var by = document.createElement('p');
          by.className = 'post-byline';
          by.innerHTML = parts.join('<span class="byline-sep">&middot;</span>');
          anchor.insertAdjacentElement('afterend', by);
        }
      }

      linkFigureRefs(el);

      // The follow box goes right after the last paragraph, before the citation and reference sections.
      var follow = document.createElement('aside');
      follow.className = 'follow-box';
      follow.innerHTML = FOLLOW_BOX;
      var backMatter = Array.prototype.find.call(el.children, function (n) {
        return /^H[2-4]$/.test(n.tagName) && /^(Citation|Notes & References|Sources|References)\b/.test(n.textContent.trim());
      });
      el.insertBefore(follow, backMatter || null);
    })
    .catch(function () {
      el.innerHTML = '<p>Could not load <code>post.md</code>. When previewing locally, run ' +
        '<code>python3 -m http.server</code> in the website folder and open <code>http://localhost:8000</code>.</p>';
    });
})();
