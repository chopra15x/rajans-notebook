#!/usr/bin/env python3
"""Rajan's notebook — tiny static site generator (no dependencies).

Layout:
  notes/<slug>/note.md     front matter (key: value lines between ---), then the summary
  notes/<slug>/notes.pdf   optional (pages are counted for the card)
  notes/<slug>/cover.png   optional 2:1 picture for the card and for link previews (800x400)
  notes/<slug>/source.zip  optional (LaTeX / Overleaf source)
  notes/<slug>/slides.pdf  optional: the lesson's own slides, unchanged (front matter: slides_label; credit them in the body)

Front matter keys:
  title   full title (note page)          short  short title (card)
  sub     one-line "what is this" (card)  blurb  one or two lines (note page, link preview)
  date    YYYY-MM-DD                      order  number, higher = first among the same date
  type    own notes | video | article     tags   comma separated: quantum, crypto, ...
  source  URL of the original video/article (optional)
  by      channel or author (video / article)   length  "18 min" (video) or "8 min read" (article)

Videos and articles: no PDF needed. Put the notes in the body, e.g.
  ### main points
  - ...
  ### timestamps
  - [12:40] period finding        <- [mm:ss] / [h:mm:ss] becomes a link to that moment
  ### how it connects
  - see [Fourier notes](../fourier/) page 9
A YouTube source is shown with YouTube's own player (youtube-nocookie.com) on the note page.
Never copy transcripts or screenshots from someone else's video — notes in our own words only.

Run:  python3 build.py   -> index.html, notes/<slug>/index.html, notes.json
      read/index.html is the flip-book reader: read/?n=<slug>
"""
import html, json, os, re, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://chopra15x.github.io/rajans-notebook/"     # absolute URL, needed for link previews
SITE = "Rajan's notebook"
SUB = "notes on things i read, watch and learn"
INTRO = "mostly quantum computing and post-quantum cryptography — explained from scratch, with pictures."
import hashlib
READER_V = hashlib.sha1(open(os.path.join(ROOT, "read", "index.html"), "rb").read()).hexdigest()[:7]
FILTERS = ["all", "quantum", "crypto", "video", "article", "own notes"]
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect x='1' y='1' width='30' height='30' fill='%23f7f4ec' stroke='%232a2723' stroke-width='2'/%3E"
           "%3Ctext x='16' y='22' font-family='monospace' font-size='17' font-weight='700' text-anchor='middle' "
           "fill='%231f1d1a'%3ER%3C/text%3E%3C/svg%3E")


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
        elif t.startswith("### "):
            flush(); out.append("<h3>" + inline(t[4:]) + "</h3>")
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


def count_pages(path):
    """Page count via Ghostscript if available (LaTeX PDFs hide it in compressed streams)."""
    import shutil, subprocess
    if not os.path.exists(path):
        return 0
    gs = shutil.which("gs")
    if gs:
        ps = path.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        try:
            out = subprocess.run([gs, "-q", "-dNODISPLAY", "-dNOSAFER", "-c",
                                  f"({ps}) (r) file runpdfbegin pdfpagecount = quit"],
                                 capture_output=True, text=True, timeout=60).stdout.strip()
            if out.isdigit():
                return int(out)
        except Exception:
            pass
    data = open(path, "rb").read()
    counts = [int(c) for c in re.findall(rb"/Count\s+(\d+)", data)]
    return max(counts) if counts else 0


def read_note(slug):
    d = os.path.join(ROOT, "notes", slug)
    raw = open(os.path.join(d, "note.md"), encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    files = sorted(os.listdir(d))
    has_pdf = "notes.pdf" in files
    meta.update(
        slug=slug,
        body=m.group(2).strip(),
        tags=[t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
        pdf="notes.pdf" if has_pdf else None,
        pages=count_pages(os.path.join(d, "notes.pdf")) if has_pdf else 0,
        cover="cover.png" if "cover.png" in files else None,
        slides="slides.pdf" if "slides.pdf" in files else None,
        zip="source.zip" if "source.zip" in files else None,
    )
    meta.setdefault("title", slug)
    meta.setdefault("short", meta["title"])
    return meta


def youtube_id(url):
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/))([A-Za-z0-9_-]{11})", url or "")
    return m.group(1) if m else None


def nice_date(s):
    try:
        return datetime.date.fromisoformat(s).strftime("%-d %b %Y").lower()
    except Exception:
        return s or "——"


def head(title, css, desc, image, url):
    og = [("og:type", "website"), ("og:site_name", SITE), ("og:title", title), ("og:description", desc),
          ("og:url", url)]
    if image:
        og += [("og:image", image), ("og:image:width", "1200" if image.endswith("og.png") else "800"),
               ("og:image:height", "630" if image.endswith("og.png") else "400")]
    metas = "\n".join(f'<meta property="{k}" content="{esc(v)}">' for k, v in og)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{metas}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{css}">
</head>
<body>
  <div class="page">
"""


def header(home, intro=False):
    extra = f'\n      <p class="intro">{esc(INTRO)}</p>' if intro else ""
    return f"""    <header>
      <h1><a href="{home}">{esc(SITE)}</a></h1>
      <p class="sub">{esc(SUB)}</p>{extra}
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
    kind = n.get("type", "own notes")
    links = []
    if n["pdf"]: links += ["book", "pdf"]
    if kind == "video": links += ["watch", "notes"]
    elif kind == "article": links += ["read", "notes"]
    elif n.get("source") or n["zip"]: links.append("source")
    if kind in ("video", "article"):
        info = " · ".join(x for x in [kind, n.get("by", ""), n.get("length", "")] if x)
    else:
        info = f"{kind} · {nice_date(n.get('date', ''))}"
    keys = "|".join(n["tags"] + [n.get("type", "own notes")])
    text = " ".join([n.get("title", ""), n.get("blurb", ""), re.sub(r"[#*`\[\]]", "", n["body"]), n.get("by", ""), " ".join(n["tags"]), n.get("type", "")]).lower()
    return f"""      <a class="card" href="{href}" data-tags="{esc(keys)}" data-text="{esc(text)}">
        <div class="meta">{esc(info)}</div>
        <div class="title">{esc(n.get('title', n['slug']))}</div>
        <p class="blurb">{inline(n.get('blurb', ''))}</p>
        <div class="links">{''.join(f'<span>{l}</span>' for l in links)}</div>
      </a>
"""


def note_page(n):
    btns = []
    if n["pdf"]:
        btns.append(f'<a class="btn" href="../../read/?n={n["slug"]}&amp;v={READER_V}">read as book</a>')
        btns.append(f'<a class="btn" href="{n["pdf"]}">open pdf</a>')
    if n["slides"]: btns.append(f'<a class="btn" href="{n["slides"]}">{esc(n.get("slides_label", "original slides"))} (pdf)</a>')
    if n["zip"]: btns.append(f'<a class="btn" href="{n["zip"]}">latex source (zip)</a>')
    yt = youtube_id(n.get("source", ""))
    kind = n.get("type", "own notes")
    if n.get("source"):
        label = "watch on youtube" if yt else {"video": "watch original", "article": "read original"}.get(kind, "original source")
        btns.append(f'<a class="btn" href="{esc(n["source"])}">{label}</a>')
    url = f"{BASE}notes/{n['slug']}/"
    image = f"{url}{n['cover']}" if n["cover"] else f"{BASE}og.png"
    desc = n.get("sub") or n.get("blurb", "")
    pages = f" · {n['pages']} pages" if n["pages"] else ""
    if kind in ("video", "article"):
        pages = "".join(f" · {esc(x)}" for x in [n.get("by", ""), n.get("length", "")] if x)
    body = markdown(n['body'])
    video = (f"""      <div class="box"><div class="label">video</div><div class="yt"><iframe src="https://www.youtube-nocookie.com/embed/{yt}" title="{esc(n['title'])}" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe></div></div>
""") if yt else ""
    if n.get("source"):   # [12:40] -> link to that moment of the video
        def stamp(m):
            parts = [int(x) for x in m.group(1).split(":")]
            sec = sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
            if yt:
                href = f"https://www.youtube.com/watch?v={yt}&amp;t={sec}s"
            else:
                href = esc(n["source"])
            return f'<a class="ts" href="{href}">{m.group(1)}</a>'
        body = re.sub(r"\[((?:\d{1,2}:)?\d{1,2}:\d{2})\]", stamp, body)
    parts = [head(f"{n['title']} — {SITE}", "../../style.css", desc, image, url), header("../../"),
             f"""    <div class="note">
      <a class="back" href="../../">&larr; all notes</a>
      <h2>{esc(n['title'])}</h2>
      <div class="meta">{esc(n.get('type', 'own notes'))} · {esc(nice_date(n.get('date', '')))} · {esc(', '.join(n['tags']))}{pages}</div>
{video}{body}
      <div class="btns">{' '.join(btns)}</div>
"""]
    if n["pdf"]:
        parts.append(f"""      <div class="box"><div class="label">notes.pdf</div><iframe src="{n['pdf']}" title="notes pdf"></iframe></div>
""")
    if n["slides"]:
        parts.append(f"""      <div class="box"><div class="label">{esc(n.get('slides_label', 'original slides'))} (pdf)</div><iframe src="{n['slides']}" title="original slides pdf" loading="lazy"></iframe></div>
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
    og = f"{BASE}og.png" if os.path.exists(os.path.join(ROOT, "og.png")) else None
    index = (head(SITE, "style.css", f"{SUB} — {INTRO}", og, BASE) + header("./", intro=True) +
             f'    <div class="bar">\n{bar}      <input class="search" placeholder="/ search">\n    </div>\n\n'
             '    <div class="grid">\n' + "".join(card(n) for n in notes) + "    </div>\n"
             '    <p class="empty">nothing here yet.</p>\n\n' +
             FOOT.format(left=f'<span id="count">{len(notes)} notes</span>', script=SCRIPT))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    with open(os.path.join(ROOT, "notes.json"), "w", encoding="utf-8") as f:
        json.dump([{"slug": n["slug"], "title": n["title"]} for n in notes], f, ensure_ascii=False, indent=1)
    print(f"built {len(notes)} notes:", ", ".join(f"{n['slug']} ({n['pages']} p)" for n in notes))


if __name__ == "__main__":
    main()
