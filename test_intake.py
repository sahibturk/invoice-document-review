import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from intake import parse, scan


class Review(unittest.TestCase):
    text = Path('samples/a.txt').read_text()

    def test_one_balanced(self):
        self.assertEqual([r[1] for r in scan(Path('samples')) if r[0]=='Balanced'], ['a.txt'])

    def test_duplicates_both_sides(self):
        self.assertEqual(sum('Duplicate' in r[-1] for r in scan(Path('samples'))), 2)

    def test_ambiguous(self):
        self.assertIn('Check Total', parse(self.text+'Total: 1180.00')[1])

    def test_cent(self):
        self.assertIn('Totals disagree', parse(self.text.replace('1180.00','1180.01'))[1])

    def test_invalid_calendar(self):
        self.assertIn('Invalid date', parse(self.text.replace('04-05','02-30'))[1])

    def test_missing(self):
        self.assertIn('Check Tax', parse(self.text.replace('Tax:', 'VAT:'))[1])

    def test_bad_bytes(self):
        with TemporaryDirectory() as d:
            (Path(d)/'bad.txt').write_bytes(b'\xff')
            self.assertEqual(scan(Path(d))[0][2], 'Failed')
