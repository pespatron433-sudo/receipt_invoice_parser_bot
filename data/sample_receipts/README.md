# Sample Receipt & Invoice Assets

This directory contains mock assets generated dynamically to test and demo the Receipt Invoice Parser Bot.

## Sample Assets Overview

1. **`starbucks_receipt.png`**:
   - **Type**: Scanned print image.
   - **Generation**: Created using Pillow to render text onto a canvas.
   - **Purpose**: Tests Tesseract OCR processing and heuristic parsing of receipts, totals, tax, and small retail line items.

2. **`aws_invoice.pdf`**:
   - **Type**: Scanned (image-based) PDF.
   - **Generation**: Created by saving a Pillow image canvas directly as a PDF.
   - **Purpose**: Exercises the PDF conversion fallback layer (`pdf2image` rendering pages to PIL images) and subsequent OCR extraction.

3. **`aws_invoice_digital.pdf`**:
   - **Type**: Digital PDF (with selectable text).
   - **Generation**: Created using `reportlab` canvas to output high-fidelity selectable vector text.
   - **Purpose**: Exercises the high-performance digital parsing pipeline via `pdfplumber` which extracts values immediately without OCR overhead.

## Generating Samples

To generate or refresh these files on demand, activate your environment and execute:

```powershell
# Generate image and scanned PDF
python data/sample_receipts/generate_samples.py

# Generate digital PDF (requires reportlab)
python data/sample_receipts/generate_digital.py
```
