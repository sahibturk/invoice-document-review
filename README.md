# Before an invoice enters the books

Two identical invoices can both add up. This intake check flags both copies, keeps the filename beside the extracted fields and sends arithmetic errors to a reviewer.

[See the five-file review queue](example/review.csv) · [Inspect the input format](samples/a.txt)

## Try it locally

Python 3.10+ runs the synthetic text fixtures without external packages.

    python intake.py samples
    python -m unittest discover -v

Open out/index.html locally or filter out/review.csv by Review. The next run replaces both files. For PDF input install Poppler utilities. For photos or scanned PDFs also install Tesseract with English data. On Ubuntu use the poppler-utils and tesseract-ocr packages. Verify pdftotext, pdftoppm and tesseract are on PATH.

    python intake.py private

Place only authorized documents in private/. Use a patched, isolated environment for third-party files. Parsing runs locally. The report contains invoice data, so restrict access to it.

## What happens to each file

| Synthetic input | Decision | Reviewer action |
|---|---|---|
| a.txt | Balanced | Verify against the purchase order |
| b.txt | Review | Resolve ₹1 difference |
| c.txt and d.txt | Review | Check vendor and invoice ID before booking either copy |
| e.txt | Review | Obtain missing tax field |

The parser expects one invoice per file, with each label on its own line as in the fixture. Use INR amounts with two decimals and no grouping marks. Net subtotal plus tax must equal total in integer paise. The duplicate key is case-insensitive vendor plus invoice ID within the current batch. A read failure is a queue item, so other documents can still be checked.

Text PDFs use their text layer. Image-only PDFs use first-page OCR. Every OCR result requires human review. A partial text layer can produce missing fields. Multi-page scans, arbitrary vendor layouts, prior-batch duplicates, line items and tax compliance are outside scope. Balanced means arithmetic and required fields passed. Nobody should approve a payment on that basis alone.

The optional integration test uses reportlab to generate a PDF, rasterizes it with Poppler and checks the OCR copy against the original. It skips when these tools are absent.
