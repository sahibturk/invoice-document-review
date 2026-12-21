import csv
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from report import publish


class Export(unittest.TestCase):
    def test_untrusted_labels_and_negative_numbers(self):
        with TemporaryDirectory() as folder:
            origin = Path.cwd()
            try:
                os.chdir(folder)
                publish('Review', 'Demo', ['ID', 'Name', 'Amount'],
                        [('=1+1', '<script>bad()</script>', -100)], [])
                self.assertNotIn('<script>bad()', Path('out/index.html').read_text())
                with open('out/review.csv', encoding='utf-8-sig') as f:
                    row = list(csv.reader(f))[1]
                self.assertEqual(row[0], "'=1+1")
                self.assertEqual(row[2], '-100')
            finally:
                os.chdir(origin)
