#!/usr/bin/env python3
"""Local Markdown→PDF with the production report CSS; no scientific calls.

Optional local dependencies: Markdown and WeasyPrint. The host may instead
use the bundled CSS with its own local renderer; no installer runs here.
"""
import argparse
import base64
import hashlib
from html import escape
from html.parser import HTMLParser
import json
import mimetypes
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

TABLE_STEPS = ((13, 5.5), (10, 6.5), (7, 7.5), (5, 8.5))
PRINT_GUARDS = """
h1,h2,h3,h4 { break-after: avoid; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th,td { overflow-wrap: anywhere; word-break: break-all; }
pre { overflow-wrap: anywhere; }
img { max-height: 220mm; object-fit: contain; }
figure { margin: 8pt 0; break-inside: avoid; }
figcaption { font-size: 9pt; color: #444; text-align: center; }
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resize_tables(body):
    """Apply production's column thresholds without depending on browser JS."""
    def table(match):
        text = match[0]
        row = re.search(r'<tr\b[^>]*>(.*?)</tr>', text, re.S | re.I)
        columns = len(re.findall(r'<t[hd]\b', row[1], re.I)) if row else 0
        for threshold, size in TABLE_STEPS:
            if columns >= threshold:
                text = text.replace('<table>', f'<table style="font-size:{size:g}pt">', 1)
                padding = '2pt 3pt' if size <= 6.5 else '3pt 4pt'
                text = re.sub(r'<(th|td)>', lambda m: f'<{m[1]} style="padding:{padding}">', text)
                break
        return text
    return re.sub(r'<table\b[^>]*>.*?</table>', table, body, flags=re.S | re.I)


class LocalImages(HTMLParser):
    """Embed only existing study-local images; never fetch a remote image."""
    def __init__(self, root):
        super().__init__(convert_charrefs=False)
        self.root = root.resolve()
        self.parts = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag not in {'img', 'link', 'script', 'iframe', 'object', 'embed', 'style'}:
            self.parts.append(self.get_starttag_text())
            return
        if tag != 'img':
            raise ValueError(f'Active/external HTML element is not supported: {tag}')
        attrs = dict(attrs)
        source = attrs.get('src', '')
        url = urlsplit(source)
        if url.scheme or url.netloc or url.query or url.fragment:
            raise ValueError('Images must be local paths: download external figures before exporting')
        path = (self.root / unquote(url.path)).resolve()
        if not path.is_relative_to(self.root) or not path.is_file():
            raise ValueError('Image is missing or outside the study directory: ' + source)
        kind = mimetypes.guess_type(path.name)[0]
        if kind not in {'image/png', 'image/jpeg', 'image/svg+xml', 'image/gif', 'image/webp'}:
            raise ValueError('Unsupported report image format: ' + source)
        attrs['src'] = 'data:' + kind + ';base64,' + base64.b64encode(path.read_bytes()).decode()
        self.images.append({'path': path.relative_to(self.root).as_posix(), 'sha256': sha(path)})
        self.parts.append('<img ' + ' '.join(f'{k}="{escape(v or "", quote=True)}"' for k, v in attrs.items()) + '>')

    def handle_startendtag(self, tag, attrs):
        if tag == 'img':
            self.handle_starttag(tag, attrs)
        else:
            self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.parts.append('</' + tag + '>')

    def handle_data(self, value):
        self.parts.append(value)

    def handle_entityref(self, name):
        self.parts.append('&' + name + ';')

    def handle_charref(self, name):
        self.parts.append('&#' + name + ';')


def document_html(source, css):
    try:
        import markdown
    except ImportError as error:
        raise RuntimeError('Local renderer requires the Markdown package; use host-approved local installation or another renderer') from error
    body = markdown.markdown(source.read_text(), extensions=['tables', 'fenced_code', 'nl2br'])
    parser = LocalImages(source.parent)
    parser.feed(body)
    parser.close()
    def caption(match):
        image = match[1]
        alt = re.search(r'\balt="([^"]*)"', image)
        label = '<figcaption>' + alt[1] + '</figcaption>' if alt and alt[1] else ''
        return '<figure>' + image + label + '</figure>'
    body = re.sub(r'<p>\s*(<img\b[^>]*>)\s*</p>', caption, ''.join(parser.parts), flags=re.I)
    html = ('<!doctype html><html><head><meta charset="utf-8"><style>' + css + '\n' + PRINT_GUARDS
            + '</style></head><body>' + resize_tables(body) + '</body></html>')
    return html, parser.images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Reviewed Markdown report; relative images resolve beside this file')
    parser.add_argument('--output', type=Path, required=True, help='Local .pdf output')
    parser.add_argument('--html', type=Path, help='Optional standalone local HTML preview')
    parser.add_argument('--manifest', type=Path, help='Optional export receipt; stdout always reports the result')
    args = parser.parse_args()
    source = args.source.resolve()
    if args.output.suffix.lower() != '.pdf':
        parser.error('--output must end in .pdf')
    if source in {args.output.resolve(), args.html.resolve() if args.html else None, args.manifest.resolve() if args.manifest else None}:
        parser.error('Export paths must not overwrite the reviewed source')
    paths = [p.resolve() for p in (args.output, args.html, args.manifest) if p is not None]
    if len(set(paths)) != len(paths):
        parser.error('PDF, HTML and receipt require separate output paths')
    css_path = Path(__file__).resolve().parents[1] / 'assets/report.css'
    html, images = document_html(source, css_path.read_text())
    try:
        from weasyprint import HTML, default_url_fetcher
    except ImportError as error:
        raise RuntimeError('Local PDF export requires WeasyPrint; use host-approved local installation or the bundled CSS with another local renderer') from error

    def fetch(url, *a, **kw):
        # HTML embeds images as data URIs. Citation hyperlinks remain links;
        # rendering never contacts a network service or reads another file.
        if urlsplit(url).scheme != 'data':
            raise ValueError('External resources are disabled for local report export')
        return default_url_fetcher(url, *a, **kw)

    rendered = HTML(string=html, url_fetcher=fetch).render()
    if not rendered.pages:
        raise ValueError('Renderer produced no pages')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    rendered.write_pdf(args.output)
    if not args.output.read_bytes().startswith(b'%PDF-'):
        raise ValueError('Export is not a PDF document')
    if args.html:
        args.html.parent.mkdir(parents=True, exist_ok=True)
        args.html.write_text(html)
    record = {'status': 'rendered_requires_host_visual_review', 'format': 'pdf',
              'path': str(args.output.resolve()), 'sha256': sha(args.output), 'pages': len(rendered.pages),
              'source_path': str(source), 'source_sha256': sha(source), 'css_sha256': sha(css_path),
              'images': images, 'renderer': 'WeasyPrint', 'network_calls': 0,
              'scientific_calls': 0, 'semantic_review': 'Use the existing reviewed evidence; not independently checked by this renderer'}
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
