#!/usr/bin/env python3
"""Generate the collection page from the canonical home page (stdlib only)."""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected exactly one occurrence of {old!r}')
    return text.replace(old, new, 1)


def archive_html(home):
    html = replace_once(home, 'data-page="home"', 'data-page="archive"')
    html = replace_once(html, '<main id="home-page">', '<main hidden="" id="home-page">')
    html = replace_once(html, '<main hidden="" id="archive-page">', '<main id="archive-page">')
    # Keep the hidden hero from starting a high-priority image download.
    pattern = r'<img\b[^>]*\bclass="hero-slide current"[^>]*>'
    matches = list(re.finditer(pattern, html))
    if len(matches) != 1:
        raise ValueError('Expected one current hero image')
    tag = matches[0].group()
    tag, count = re.subn(r'(?<=\s)(src|srcset)="', r'data-\1="', tag)
    if count != 2:
        raise ValueError('The hero must have src and srcset')
    return replace_once(html, matches[0].group(), tag)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without writing')
    parser.add_argument('--dist', action='store_true', help='Create a clean static deployment folder')
    args = parser.parse_args()
    target = ROOT / 'colecciones.html'
    output = archive_html((ROOT / 'index.html').read_text(encoding='utf-8'))
    if args.check or args.dist:
        if target.read_text(encoding='utf-8') != output:
            raise SystemExit('colecciones.html is out of date. Run python tools/build.py')
        print('PASS: generated collection page')
    else:
        target.write_text(output, encoding='utf-8', newline='\n')
        print('Updated colecciones.html')
    if args.dist:
        dist = ROOT / 'dist'
        if dist.exists():
            raise SystemExit('dist/ already exists; move or remove it before rebuilding')
        dist.mkdir()
        for name in ('index.html', 'colecciones.html', '404.html', 'styles.css', 'app.js', '_headers'):
            shutil.copy2(ROOT / name, dist / name)
        shutil.copytree(ROOT / 'assets', dist / 'assets')
        print('Created dist/ with public files only')


if __name__ == '__main__':
    main()
