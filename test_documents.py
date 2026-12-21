"""Integration tests run when Poppler and Tesseract are available."""
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from intake import scan


class FileHandling(unittest.TestCase):
    def test_failed_pdf_does_not_drop_good_document(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / 'damaged.pdf').write_bytes(b'not a PDF')
            shutil.copy('samples/a.txt', path)
            self.assertEqual([r[0] for r in scan(path)], ['Balanced', 'Review'])

    @unittest.skipUnless(shutil.which('tesseract') and shutil.which('pdftoppm')
                         and shutil.which('pdftotext'), 'Install Poppler and Tesseract')
    def test_scanned_duplicate(self):
        try:
            from reportlab.pdfgen.canvas import Canvas
        except ImportError:
            self.skipTest('Install reportlab to generate a PDF fixture')
        with TemporaryDirectory() as folder:
            path = Path(folder)
            pdf = path / 'invoice.pdf'
            page = Canvas(str(pdf))
            page.setFont('Helvetica', 20)
            for i, line in enumerate(Path('samples/a.txt').read_text().splitlines()):
                page.drawString(50, 750 - 35*i, line)
            page.save()
            self.assertEqual(scan(path)[0][0], 'Balanced')
            subprocess.run(['pdftoppm', '-singlefile', '-png', str(pdf), str(path/'scan')],
                           check=True, timeout=30)
            rows = scan(path)
            self.assertEqual(rows[1][2], 'OCR')
            self.assertEqual(rows[1][3:9], rows[0][3:9])
            self.assertTrue(all('Duplicate' in r[-1] for r in rows))
