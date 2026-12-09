"""Validate local files, HTML fragment targets and unique IDs without network requests."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicates = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == 'id':
                if value in self.ids:
                    self.duplicates.append(value)
                self.ids.add(value)
            if key in ('href', 'src') and value:
                self.links.append(value)

pages = list(ROOT.glob('*.html')) + list((ROOT / 'locales').glob('*/*.html'))
parsed = {}
for page in pages:
    parser = Links()
    parser.feed(page.read_text())
    parsed[page.resolve()] = parser
failures = []
for page, parser in parsed.items():
    failures.extend(f'{page.relative_to(ROOT)}: duplicate id {value}' for value in parser.duplicates)
    for value in parser.links:
        url = urlsplit(value)
        if url.scheme or url.netloc:
            continue
        destination = (page.parent / unquote(url.path)).resolve() if url.path else page
        if not destination.exists():
            failures.append(f'{page.relative_to(ROOT)}: missing file {value}')
        elif url.fragment and destination in parsed and unquote(url.fragment) not in parsed[destination].ids:
            failures.append(f'{page.relative_to(ROOT)}: missing fragment {value}')
for failure in failures:
    print(failure)
print(f'{len(pages)} HTML pages checked; {len(failures)} local file, fragment or ID errors')
raise SystemExit(bool(failures))
