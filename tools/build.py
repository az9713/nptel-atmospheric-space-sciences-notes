"""Deterministic, source-free build of the static study reader."""
import hashlib
import html
import json
import re
from pathlib import Path

import markdown
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
TITLE = 'Atmospheric and Space Sciences'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render(source):
    source = re.sub(r'<details(?![^>]*\bmarkdown=)([^>]*)>',
                    r'<details markdown="1"\1>', source)
    stash = {}
    pieces = re.split(r'(```[^\n]*\n.*?```)', source, flags=re.S)
    pattern = re.compile(r'\$\$.*?\$\$|(?<![\\$])\$(?!\$)(?:\\.|[^$\\\n])*?(?<!\\)\$(?!\$)', re.S)
    for index in range(0, len(pieces), 2):
        def save(match):
            key = f'MATHPLACEHOLDER{len(stash):06d}END'
            stash[key] = html.escape(match.group(0), quote=False)
            return key
        pieces[index] = pattern.sub(save, pieces[index])
    result = markdown.markdown(''.join(pieces), extensions=[
        'fenced_code', 'tables', 'toc', 'sane_lists', 'md_in_html'])
    for key, value in stash.items():
        result = result.replace(key, value)
    soup = BeautifulSoup(result, 'html.parser')
    if soup.h1:
        soup.h1.decompose()
    for table in soup.select('table'):
        table.wrap(soup.new_tag('div', attrs={'class': 'tablewrap', 'tabindex': '0'}))
    for pre in soup.select('pre'):
        pre.wrap(soup.new_tag('div', attrs={'class': 'codewrap'}))
    return str(soup)


def shell(title, body, chapters, current=''):
    navigation = ''.join(
        f'<a href="{c["id"]}.html" {"aria-current=page" if current == c["id"] else ""}>'
        f'<span>{int(c["id"][2:]):02d}</span> {html.escape(c["title"])}</a>' for c in chapters)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Independent IIT Roorkee NPTEL study notes: 60 lectures, derivations, worked exercises, and executable laboratories.">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'">
<title>{html.escape(title)} · Atmospheric and Space Sciences</title>
<link rel="stylesheet" href="assets/reader.css"><script defer src="assets/math-config.js"></script>
<script defer src="assets/mathjax-tex-svg.js"></script><script defer src="assets/reader.js"></script>
</head><body><a class="skip" href="#main">Skip to content</a><div class="shell">
<aside><a class="brand" href="index.html">Atmosphere <br>&amp; space</a><p>IIT Roorkee / NPTEL<br>Independent study edition</p>
<button id="menu" aria-controls="navigation" aria-expanded="false">Contents</button>
<nav id="navigation" aria-label="Study edition"><a href="index.html">Start and find a chapter</a><a href="source-map.html">Lecture and evidence map</a>
<a href="study-guide.html">Study guide and notation</a><a href="laboratory.html">Interactive laboratories</a><a href="references.html">References and scope</a>{navigation}</nav>
</aside><main id="main">{body}<footer><p>Original study notes. Course and recordings: Prof. M. V. Sunil Krishna, IIT Roorkee / NPTEL.</p>
<p><a href="source-map.html">Evidence and coverage</a> · <a href="https://github.com/az9713/nptel-atmospheric-space-sciences-notes">Source repository</a></p></footer></main></div></body></html>'''


def build():
    plan = json.loads((ROOT / 'plan/outline.json').read_text(encoding='utf-8'))
    chapters = [c for c in plan if (ROOT / 'chapters' / f'{c["id"]}.md').exists()]
    manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
    records = manifest['recordings']
    lectures = {r['lecture']: r for r in records if r['lecture']}
    artifacts = []

    def write(name, title, body, current='', purpose='reader page'):
        path = ROOT / name
        path.write_text(shell(title, body, chapters, current), encoding='utf-8', newline='\n')
        artifacts.append(dict(path=name, purpose=purpose, sha256=digest(path),
                              source_dependencies=[c['id'] for c in chapters] if not current else [current]))

    for index, chapter in enumerate(chapters):
        stem = chapter['id']
        source = ROOT / 'chapters' / f'{stem}.md'
        body = render(source.read_text(encoding='utf-8'))
        parsed = BeautifulSoup(body, 'html.parser')
        toc = ''.join(f'<li><a href="#{h["id"]}">{html.escape(h.get_text(" ", strip=True))}</a></li>'
                      for h in parsed.select('h2[id]'))
        source_links = ', '.join(f'<a href="{lectures[n]["url"]}">{n}</a>' for n in chapter['lectures'])
        objectives = ''.join(f'<li>{html.escape(o)}</li>' for o in chapter['objectives'])
        lab_path = ROOT / 'labs' / f'{stem}.py'
        lab = ''
        if lab_path.exists():
            lab = f'<details class="lab"><summary>Executable Python laboratory</summary><p><a href="labs/{stem}.py">Download source</a>. Python 3.11+; standard library only.</p><pre><code>{html.escape(lab_path.read_text(encoding="utf-8"))}</code></pre></details>'
        previous = chapters[index-1]['id'] + '.html' if index else 'index.html'
        following = chapters[index+1]['id'] + '.html' if index+1 < len(chapters) else 'study-guide.html'
        header = f'<p class="meta">Chapter {int(stem[2:])} / Lectures {source_links}</p><h1>{html.escape(chapter["title"])}</h1>'
        header += f'<div class="objectives"><strong>What you will learn</strong><ul>{objectives}</ul><p><strong>Prerequisites:</strong> {html.escape(chapter["prerequisites"])}</p></div>'
        controls = f'<div class="toolbar"><button id="solutions">Open solutions and code</button><button id="print">Print / save PDF</button><a href="chapters/{stem}.md">Editable notes</a></div>'
        write(f'{stem}.html', chapter['title'], header + controls + f'<details class="toc"><summary>In this chapter</summary><ul>{toc}</ul></details><article>{body}{lab}</article><div class="pager"><a rel="prev" href="{previous}">Previous</a><a rel="next" href="{following}">Next</a></div>', stem)
        chapter['words'] = len(re.findall(r'\b[\w-]+\b', source.read_text(encoding='utf-8')))
        chapter['sha256'] = digest(source)

    overview = render((ROOT / 'overview.md').read_text(encoding='utf-8'))
    cards = ''.join(f'<li class="chapter-card"><span class="chapter-number">{int(c["id"][2:]):02d}</span><div><a href="{c["id"]}.html">{html.escape(c["title"])}</a><p>Lectures {", ".join(map(str,c["lectures"]))} · {html.escape(c["objectives"][0])}</p></div></li>' for c in chapters)
    hero = '<div class="horizon" aria-hidden="true"><span>Neutral gas</span><span>Ionized atmosphere</span><span>Magnetized particles</span></div>'
    write('index.html', TITLE, f'<h1>From a column of air<br>to a magnetized plasma.</h1>{hero}{overview}<label for="search">Find a chapter</label><input id="search" type="search" placeholder="Try clouds, Debye, Coriolis, or aurora"><p id="search-status" aria-live="polite">{len(chapters)} chapters</p><ol class="chapter-list">{cards}</ol>')
    rows = []
    for record in records:
        number = record['lecture']
        chapter = next((c for c in chapters if number in c['lectures']), None)
        destination = f'<a href="{chapter["id"]}.html">{chapter["id"]}</a>' if chapter else 'Orientation promo'
        duration = record['duration_seconds']
        rows.append(f'<tr><td>{record["playlist_position"]}</td><td>{number or "—"}</td><td><a href="{record["url"]}">{html.escape(record["title"])}</a></td><td>{int(duration)//60}:{int(duration)%60:02d}</td><td>{record.get("caption_kind","missing")}</td><td>{destination}</td></tr>')
    source_text = render((ROOT / 'source-map.md').read_text(encoding='utf-8'))
    write('source-map.html', 'Lecture and evidence map', '<h1>Lecture and evidence map</h1>'+source_text+'<div class="tablewrap" tabindex="0"><table><thead><tr><th>Playlist</th><th>Lecture</th><th>Original recording</th><th>Duration</th><th>Caption track</th><th>Notes</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>')
    for stem, title in [('study-guide','Study guide and notation'), ('references','References and scope'), ('laboratory','Interactive laboratories')]:
        content = render((ROOT / f'{stem}.md').read_text(encoding='utf-8'))
        write(f'{stem}.html', title, f'<h1>{title}</h1>{content}')
    (ROOT / 'book.json').write_text(json.dumps(dict(title=TITLE, chapters=chapters), indent=2, ensure_ascii=False)+'\n', encoding='utf-8', newline='\n')
    for chapter in chapters:
        stem = chapter['id']
        for name, purpose in [(f'chapters/{stem}.md','editable explanatory source'),
                              (f'labs/{stem}.py','executable finite model checks')]:
            artifacts.append(dict(path=name, purpose=purpose, sha256=digest(ROOT/name),
                                  source_dependencies=chapter['lectures']))
    for path in sorted((ROOT / 'assets/figures').glob('*')):
        artifacts.append(dict(path=path.relative_to(ROOT).as_posix(),
                              purpose='original model figure; SVG and PNG are alternative representations',
                              sha256=digest(path), source_dependencies=['tools/make_figures.py']))
    (ROOT / 'artifact-manifest.json').write_text(json.dumps(dict(primary='index.html', artifacts=artifacts), indent=2)+'\n', encoding='utf-8', newline='\n')
    print(f'Built {len(chapters)} chapters and five supporting pages.')


if __name__ == '__main__':
    build()
