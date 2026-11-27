"""Publish span coordinates and authored topic associations, never transcripts."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    chapters = json.loads((ROOT / 'plan/outline.json').read_text(encoding='utf-8'))
    manifest = json.loads((ROOT / 'source-manifest.json').read_text(encoding='utf-8'))
    manifest['sources'] = [dict(id=r['id'], input=r['url'], status=r['status'],
                                coverage=r.get('coverage', {}), role=r['role'])
                           for r in manifest['recordings']]
    (ROOT / 'source-manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    by_id = {record['id']: record for record in manifest['recordings']}
    lecture_maps = []
    for path in sorted((ROOT / 'work/reading').glob('lecture-*.json')):
        row = json.loads(path.read_text(encoding='utf-8'))
        lecture_maps.append(dict(lecture=row['lecture'], method=row['method'],
                                 caption_sha256=row['caption_sha256'],
                                 inspected_spans=[dict(start_seconds=w['start'], end_seconds=w['end'])
                                                  for w in row['windows']]))
    chapter_maps = []
    for chapter in chapters:
        text = (ROOT / 'chapters' / f'{chapter["id"]}.md').read_text(encoding='utf-8')
        sections = []
        for heading in re.findall(r'^## (.+)$', text, flags=re.M):
            match = re.search(r'https://www.youtube.com/watch\?v=([\w-]+)&t=(\d+)s', heading)
            if match:
                record = by_id[match[1]]
                sections.append(dict(heading=re.sub(r'\s*\[.*', '', heading),
                                     lecture=record['lecture'], video_id=record['id'],
                                     navigation_seconds=int(match[2]),
                                     attribution='Related inspected topic span; derivations and examples are original teaching constructions.'))
        chapter_maps.append(dict(chapter=chapter['id'], lectures=chapter['lectures'],
                                 objectives=chapter['objectives'], sections=sections,
                                 evidence_classes=['caption-topic association', 'derived model under assumptions',
                                                   'original numerical construction', 'finite implementation check'],
                                 review='scientific self-review; no independent acceptance'))
    result = dict(reading_scope='Selected distributed spans, not full sequential transcript reading.',
                  lecture_maps=lecture_maps, chapter_maps=chapter_maps)
    (ROOT / 'analysis-ir.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
