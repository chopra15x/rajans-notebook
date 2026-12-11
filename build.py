#!/usr/bin/env python3
"""Rajan's notebook — tiny static site generator (no dependencies).

Layout:
  notes/<slug>/note.md   front matter (key: value lines between ---), then the summary
  notes/<slug>/notes.pdf       optional
  notes/<slug>/*.mp4           optional (first one is shown)
  notes/<slug>/source.zip      optional (LaTeX / Overleaf source)

Front matter keys: title, date (YYYY-MM-DD), type (own notes | video | article),
                   tags (comma separated: quantum, crypto, ...), source (URL, optional),
                   blurb (one line for the card), order (optional number, higher = first)

Run:  python3 build.py      -> writes index.html and notes/<slug>/index.html
"""
import html, os, re, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "Rajan's notebook"
SUB = "notes on things i read, watch and learn"
FILTERS = ["all", "quantum", "crypto", "video", "article", "own notes"]


def esc(s):
    return html.escape(s, quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s


def markdown(text):
    out, para, items = [], [], []
    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>"); para.clear()
        if items:
            out.append("<ul>" + "".join("<li>" + inline(i) + "</li>" for i in items) + "</ul>"); items.clear()
    for line in text.splitlines():
        t = line.strip()
        if not t:
            flush()
        elif t.startswith("- "):
            if para:
                out.append("<p>" + inline(" ".join(para)) + "</p>"); para.clear()
            items.append(t[2:])
        else:
            if items:
                flush()
            para.append(t)
    flush()
    return "\n".join(out)


def read_note(slug):
    d = os.path.join(ROOT, "notes", slug)
    raw = open(os.path.join(d, "note.md"), encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    files = sorted(os.listdir(d))
    meta.update(
        slug=slug,
        body=m.group(2).strip(),
        tags=[t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        pdf="notes.pdf" if "notes.pdf" in files else None,
        video=next((f for f in files if f.endswith(".mp4")), None),
        zip="source.zip" if "source.zip" in files else None,
    )
    return meta


def nice_date(s):
    try:
        return datetime.date.fromisoformat(s).strftime("%-d %b %Y").lower()
    except Exception:
        return s or "——"


def head(title, css):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{css}">
</head>
<body>
  <div class="page">
"""


def header(home):
    return f"""    <header>
      <h1><a href="{home}">{esc(SITE)}</a></h1>
      <p class="sub">{esc(SUB)}</p>
    </header>
"""


FOOT = """    <footer><span>{left}</span><span>plain html · no tracking</span></footer>
  </div>
{script}</body>
</html>
"""

SCRIPT = """<script>
(function () {
  var tags = document.querySelectorAll('.tag'), cards = document.querySelectorAll('.card'),
      q = document.querySelector('.search'), count = document.getElementById('count'),
      empty = document.querySelector('.empty'), active = 'all';
  function apply() {
    var term = q.value.trim().toLowerCase(), n = 0;
    cards.forEach(function (c) {
      var okTag = active === 'all' || c.dataset.tags.split('|').indexOf(active) >= 0;
      var okText = !term || c.dataset.text.indexOf(term) >= 0;
      c.classList.toggle('hidden', !(okTag && okText));
      if (okTag && okText) n++;
    });
    count.textContent = n + (n === 1 ? ' note' : ' notes');
    empty.style.display = n ? 'none' : 'block';
  }
  tags.forEach(function (t) {
    t.addEventListener('click', function () {
      tags.forEach(function (x) { x.classList.remove('on'); });
      t.classList.add('on'); active = t.dataset.f; apply();
    });
  });
  q.addEventListener('input', apply);
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== q) { e.preventDefault(); q.focus(); }
  });
  apply();
})();
</script>
"""


def card(n):
    href = f"notes/{n['slug']}/"
    links = []
    if n["pdf"]: links.append("pdf")
    if n["video"]: links.append("video")
    if n.get("source") or n["zip"]: links.append("source")
    keys = "|".join(n["tags"] + [n.get("type", "own notes")])
    text = " ".join([n.get("title", ""), n.get("blurb", ""), n["body"], " ".join(n["tags"]), n.get("type", "")]).lower()
    return f"""      <a class="card" href="{href}" data-tags="{esc(keys)}" data-text="{esc(text)}">
        <div class="meta">{esc(n.get('type', 'own notes'))} · {esc(nice_date(n.get('date', '')))}</div>
        <div class="title">{esc(n.get('title', n['slug']))}</div>
        <p class="blurb">{inline(n.get('blurb', ''))}</p>
        <div class="links">{''.join(f'<span>{l}</span>' for l in links)}</div>
      </a>
"""


def note_page(n):
    btns = []
    if n["pdf"]: btns.append(f'<a class="btn" href="{n["pdf"]}">open pdf</a>')
    if n["video"]: btns.append(f'<a class="btn" href="{esc(n["video"])}">animation (mp4)</a>')
    if n["zip"]: btns.append(f'<a class="btn" href="{n["zip"]}">latex source (zip)</a>')
    if n.get("source"): btns.append(f'<a class="btn" href="{esc(n["source"])}">original source</a>')
    parts = [head(f"{n.get('title', n['slug'])} — {SITE}", "../../style.css"), header("../../"),
             f"""    <div class="note">
      <a class="back" href="../../">&larr; all notes</a>
      <h2>{esc(n.get('title', n['slug']))}</h2>
      <div class="meta">{esc(n.get('type', 'own notes'))} · {esc(nice_date(n.get('date', '')))} · {esc(', '.join(n['tags']))}</div>
{markdown(n['body'])}
      <div class="btns">{' '.join(btns)}</div>
"""]
    if n["video"]:
        parts.append(f"""      <div class="box"><div class="label">animation</div><video controls preload="metadata" src="{esc(n['video'])}"></video></div>
""")
    if n["pdf"]:
        parts.append(f"""      <div class="box"><div class="label">notes.pdf</div><iframe src="{n['pdf']}" title="notes pdf"></iframe></div>
""")
    parts.append("    </div>\n")
    parts.append(FOOT.format(left=f'<a class="back" href="../../">&larr; {esc(SITE)}</a>', script=""))
    return "".join(parts)


def main():
    slugs = sorted(s for s in os.listdir(os.path.join(ROOT, "notes"))
                   if os.path.isfile(os.path.join(ROOT, "notes", s, "note.md")))
    notes = [read_note(s) for s in slugs]
    notes.sort(key=lambda n: (n.get("date", ""), float(n.get("order", 0) or 0)), reverse=True)
    for n in notes:
        with open(os.path.join(ROOT, "notes", n["slug"], "index.html"), "w", encoding="utf-8") as f:
            f.write(note_page(n))
    bar = "".join(f'      <button class="tag{" on" if f == "all" else ""}" data-f="{f}">{f}</button>\n' for f in FILTERS)
    index = (head(SITE, "style.css") + header("./") +
             f'    <div class="bar">\n{bar}      <input class="search" placeholder="/ search">\n    </div>\n\n'
             '    <div class="grid">\n' + "".join(card(n) for n in notes) + "    </div>\n"
             '    <p class="empty">nothing here yet.</p>\n\n' +
             FOOT.format(left=f'<span id="count">{len(notes)} notes</span>', script=SCRIPT))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    print(f"built {len(notes)} notes")


if __name__ == "__main__":
    main()
