"""Conservative extraction for a single supplier invoice per file."""
import argparse
import re
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from report import publish

LABELS = ('Vendor', 'Invoice', 'Date', 'Subtotal', 'Tax', 'Total')


def extract(path):
    def run(*args):
        return subprocess.run(args, check=True, capture_output=True, timeout=30,
                              encoding='utf-8').stdout

    if path.suffix.lower() == '.txt':
        return 'Text', path.read_text(encoding='utf-8-sig')
    with TemporaryDirectory() as tmp:
        if path.suffix.lower() == '.pdf':
            text = run('pdftotext', '-layout', str(path), '-')
            if text.strip():
                return 'PDF', text
            base = str(Path(tmp) / 'scan')
            run('pdftoppm', '-f', '1', '-l', '1', '-singlefile', '-scale-to', '2200',
                '-png', str(path), base)
            path = Path(base + '.png')
        return 'OCR', run('tesseract', str(path), 'stdout', '--psm', '6')


def parse(text):
    fields, issues = {}, []
    for label in LABELS:
        values = re.findall(r'^[ \t]*' + label + r'[ \t]*:[ \t]*(.*)$', text, re.I | re.M)
        if len(values) != 1 or not values[0].strip():
            issues.append('Check ' + label)
            fields[label] = ''
        else:
            fields[label] = values[0].strip()
    try:
        date.fromisoformat(fields['Date'])
    except ValueError:
        issues.append('Invalid date')
    amounts = []
    for key in LABELS[3:]:
        raw = fields[key]
        if re.fullmatch(r'[0-9]{1,12}\.[0-9]{2}', raw):
            amounts.append(int(raw.replace('.', '')))
        else:
            issues.append('Invalid ' + key)
    if len(amounts) == 3 and amounts[0] + amounts[1] != amounts[2]:
        issues.append('Totals disagree')
    return fields, issues


def scan(folder):
    records = []
    for path in sorted(folder.resolve().iterdir()):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in {'.txt','.pdf','.png','.jpg','.jpeg'}:
            continue
        try:
            mode, text = extract(path)
            fields, issues = parse(text)
            if mode == 'OCR':
                issues.append('Verify scan against original')
        except (OSError, UnicodeError, subprocess.SubprocessError) as e:
            mode, fields, issues = 'Failed', dict.fromkeys(LABELS, ''), [type(e).__name__]
        key = (fields['Vendor'].casefold(), fields['Invoice'].casefold())
        records.append((path.name, mode, fields, issues, key))
    counts = Counter(r[-1] for r in records)
    rows = []
    for name, mode, fields, issues, key in records:
        if all(key) and counts[key] > 1:
            issues.append('Duplicate in batch')
        rows.append(('Review' if issues else 'Balanced', name, mode, *fields.values(), ' | '.join(issues)))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    rows = scan(parser.parse_args().folder)
    if not rows:
        parser.error('No supported documents')
    publish('Invoice review', 'INR / one document per file / no payment approval',
            ['Status', 'File', 'Source', *LABELS, 'Reason'], rows,
            [('Files',len(rows)), ('Review',sum(r[0]=='Review' for r in rows)),
             ('Read errors',sum(r[2]=='Failed' for r in rows))])
