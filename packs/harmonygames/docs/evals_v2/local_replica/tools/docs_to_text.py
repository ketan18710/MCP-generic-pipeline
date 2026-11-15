#!/usr/bin/env python3
"""Text copies of Evals/Docs for reviewers (no openpyxl/pypdf in this environment).

Usage (from the workspace root): python3 <this file>
Writes Docs_text/ beside Evals/: one .txt per PDF (pdftotext -layout) and one .tsv per visible
xlsx sheet (stdlib zip + XML; hidden sheets are skipped, as Docs/README.md says to use visible
sheets only). Evals/ itself is left a byte copy of the package.
"""
import re
import subprocess
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'rel': 'http://schemas.openxmlformats.org/package/2006/relationships'}


def col_index(ref):
    letters = re.match(r'[A-Z]+', ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def xlsx_to_tsv(path, out_dir):
    z = zipfile.ZipFile(path)
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall('m:si', NS):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    target = {r.get('Id'): r.get('Target') for r in rels.findall('rel:Relationship', NS)}
    written = []
    for sheet in wb.find('m:sheets', NS):
        name = sheet.get('name')
        if sheet.get('state') in ('hidden', 'veryHidden'):
            continue
        rid = sheet.get('{%s}id' % NS['r'])
        part = 'xl/' + target[rid].lstrip('/').replace('xl/', '')
        root = ET.fromstring(z.read(part))
        lines = []
        for row in root.iter('{%s}row' % NS['m']):
            cells = {}
            for c in row.findall('m:c', NS):
                v = c.find('m:v', NS)
                if c.get('t') == 's' and v is not None:
                    val = shared[int(v.text)]
                elif c.get('t') == 'inlineStr':
                    val = ''.join(t.text or '' for t in c.iter('{%s}t' % NS['m']))
                else:
                    val = v.text if v is not None else ''
                cells[col_index(c.get('r'))] = (val or '').replace('\t', ' ').replace('\n', ' / ')
            if cells and any(x.strip() for x in cells.values()):
                width = max(cells) + 1
                lines.append(row.get('r') + '\t' + '\t'.join(cells.get(i, '') for i in range(width)))
        safe = re.sub(r'[^\w.-]+', '_', name)
        out = out_dir / f'{path.stem}__{safe}.tsv'
        out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        written.append(out.name)
    return written


def main():
    docs = Path('Evals/Docs')
    out_dir = Path('Docs_text')
    out_dir.mkdir(exist_ok=True)
    for pdf in sorted(docs.glob('*.pdf')):
        subprocess.run(['pdftotext', '-layout', str(pdf), str(out_dir / (pdf.stem + '.txt'))], check=True)
        print('pdf', pdf.name)
    for x in sorted(docs.glob('*.xlsx')):
        for name in xlsx_to_tsv(x, out_dir):
            print('xlsx sheet', name)


if __name__ == '__main__':
    main()
