"""Build the public search index and on-demand IMDb details. Run from any directory."""
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'watchlist.json').read_bytes()
data = json.loads(source)
edition = hashlib.sha256(source).hexdigest()[:12]
destination = root / 'watchlist-details'
destination.mkdir(exist_ok=True)
index, details = [], {}
public_fields = ('director', 'runtimeMinutes', 'imdbRating', 'imdbVotes', 'plot')
imdb_fields = ('year', 'type', 'runtime_minutes', 'genres', 'rating', 'votes', 'directors', 'writers', 'cast')
for i, title in enumerate(data['titles']):
    chunk = i // 250
    result = {k: title.get(k) for k in ('n', 'imdbId', 'title', 'year', 'type', 'genre', 'sheetRow', 'hasFullInfo')}
    result['status'] = 'not' if title.get('section') == 'pulled' else 'unknown'
    result['chunk'] = chunk
    index.append(result)
    extra = {k: title[k] for k in public_fields if title.get(k) not in (None, '')}
    fi = title.get('fullInfo')
    if fi:
        extra['fullInfo'] = {k: fi[k] for k in imdb_fields if k in fi}
    note = title.get('notes', '')
    if re.fullmatch(r"(?:[A-Za-z .'-]+ filmography|Kids (?:movies|shows|shorts|videos|video games) 1980s-early 1990s)", note or ''):
        extra['notes'] = note
    if extra:
        details.setdefault(chunk, {})[str(title['n'])] = extra

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')

for chunk in range((len(index) + 249) // 250):
    write(destination / f'{chunk}.json', details.get(chunk, {}))
write(root / 'watchlist-index.json', {'edition': edition, 'sheet': data.get('sheet'), 'snapshot': data.get('snapshot'), 'titles': index})
print(f'{len(index)} titles; {(root / "watchlist-index.json").stat().st_size:,} index bytes vs {len(source):,} original bytes')

# Update the compact, public startup snapshot embedded in each HTML document.
def embed(filename, payload):
    page = root / filename
    text = page.read_text(encoding='utf-8')
    safe_json = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    literal = '<script type="application/json" id="initialIndex">' + safe_json + '</script>'
    text, hits = re.subn(r'<script type="application/json" id="initialIndex">.*?</script>',
                         lambda match: literal, text, count=1, flags=re.DOTALL)
    if hits != 1:
        raise RuntimeError(f'Missing startup snapshot in {filename}')
    page.write_text(text, encoding='utf-8')

embed('index.html', [edition, data.get('snapshot'), [
    [t['n'], t['imdbId'], t['title'], t['year'], t['type'], t['genre'], t['sheetRow'],
     int(bool(t['hasFullInfo'])), int(t['status'] == 'not'), t['chunk']] for t in index
]])
embed('roku.html', [[t['title'],t['year'],t['type'],t['imdbId']] for t in index])
