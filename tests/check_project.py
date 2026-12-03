#!/usr/bin/env python3
"""Static integrity checks; use --release before publication."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.data, self.links = set(), {}, []
        self.current = None
        self.noindex = False
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, f"Duplicate id: {a['id']}"
            self.ids.add(a['id'])
        if tag == 'script' and a.get('type') == 'application/json':
            self.current = a['id']
        if tag == 'meta' and a.get('name') == 'robots':
            self.noindex = 'noindex' in a.get('content', '').lower()
        if tag == 'a' and a.get('target') == '_blank':
            assert 'noopener' in a.get('rel', '').split(), 'Unsafe external target'
            self.links.append(a.get('href', ''))

    def handle_data(self, data):
        if self.current:
            self.data[self.current] = json.loads(data)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.current = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='store_true')
    args = parser.parse_args()
    subprocess.run([sys.executable, str(ROOT / 'tools/build.py'), '--check'], check=True)
    pages = [Document(ROOT / name) for name in ('index.html', 'colecciones.html')]
    assert pages[0].data == pages[1].data, 'Page data differs'
    studio = pages[0].data['studio-data']
    groups = [studio['services'], studio['lengths'], studio['removals'], *[x['options'] for x in studio['extras']]]
    for group in [pages[0].data['gallery-data'], *groups]:
        assert len({x['id'] for x in group}) == len(group), 'Duplicate content identifier'
    for group in groups:
        assert all(type(x['price']) is int and x['price'] >= 0 for x in group), 'Invalid CLP price'
    assert all(x['kind'] in ('image', 'video') for x in pages[0].data['story-data'])
    refs = set()
    for name in ('index.html', 'colecciones.html', 'app.js', 'styles.css', '404.html'):
        refs.update(re.findall(r'assets/[A-Za-z0-9_.-]+\.(?:webp|png|jpe?g|mp4|svg)', (ROOT / name).read_text(encoding='utf-8')))
    missing = [ref for ref in sorted(refs) if not (ROOT / ref).is_file() or not (ROOT / ref).stat().st_size]
    assert not missing, f'Missing resources: {missing}'
    subprocess.run(['node', '--check', str(ROOT / 'app.js')], check=True)
    contact = studio['contact']
    hosts = {'instagram': {'instagram.com', 'www.instagram.com'}, 'tiktok': {'tiktok.com', 'www.tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com'}}
    for key, allowed in hosts.items():
        if not contact.get(key):
            continue
        u = urlsplit(contact[key])
        assert u.scheme == 'https' and u.hostname in allowed and not u.username and not u.password and u.port is None, f'Invalid {key} link'
        assert all(page.links.count(contact[key]) == 2 for page in pages), f'{key} links must match the configuration'
    absent = [key for key in ('whatsapp', 'instagram', 'tiktok') if not contact.get(key, '').strip()]
    print(f'PASS: syntax, data, prices, IDs, links and {len(refs)} asset references.')
    print('Pending contacts:', ', '.join(absent) or 'none')
    if args.release:
        assert not absent, 'Release blocked: missing contact details'
        assert re.fullmatch(r'[1-9]\d{7,14}', re.sub(r'\D', '', contact['whatsapp'])), 'Invalid WhatsApp number'
        assert not any(page.noindex for page in pages), 'Release blocked: noindex still enabled'
        print('PASS: commercial configuration syntax; verify actual accounts manually.')


if __name__ == '__main__':
    main()
