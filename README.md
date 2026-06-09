# Receipt Invoice Parser Bot (MVP)

A legal, small-business automation tool that accepts receipt/invoice images or PDFs, extracts structured financial data, stores it in a local SQLite database, and supports exporting records to CSV.

Built with Python, using a modular design with swappable OCR providers (local Tesseract OCR, OpenAI Vision, or Google Cloud Vision).

---

## Features (MVP v1)

- **Ingestion Support**: Handles images (`.png`, `.jpg`, `.jpeg`, `.webp`, `.tiff`, `.bmp`) and PDFs.
- **Hybrid PDF Processing**: Extracts selectable text digitally from text-based PDFs (no external OCR binary needed) and automatically falls back to rendering page images and performing OCR on scanned PDFs.
- **Regex Parsing Engine**: Heuristically parses Vendor name, Date, Total amount, Currency, VAT, and line items.
- **Deduplication**: SHA-256 hash checks prevent processing duplicate uploads, updating existing records instead.
- **Categorization**: Suggests expense categories (Meals, Travel, Software, Utilities, etc.) using a rule-based keyword match.
- **CSV & JSON Export**: Converts database logs directly into formatted CSV files or prints structured JSON.
- **Interactive CLI**: Click-based terminal client for all storage, list, and parser features.

---

## Project Structure

```
receipt_invoice_parser_bot/
├── config/
│   └── settings.py               # Config & env loader
├── core/
│   ├── extractor.py              # Orchestration pipeline
│   ├── parser.py                 # Heuristic regex parsing
│   └── categorizer.py            # Expense categorizer
├── providers/
│   ├── base.py                   # OCR provider interface
│   ├── tesseract_provider.py     # Pytesseract OCR
│   ├── openai_provider.py        # OpenAI Vision stub (v2)
│   └── google_vision_provider.py # Google Cloud Vision stub (v2)
├── ingestion/
│   ├── image_loader.py           # Image validation & hash calculation
│   └── pdf_loader.py             # Digital/Scanned PDF routing
├── storage/
│   ├── database.py               # SQLite adapters
│   └── models.py                 # ReceiptRecord data models
├── export/
│   └── csv_exporter.py           # CSV generation
├── cli/
│   └── main.py                   # Terminal entrypoint
├── data/
│   └── sample_receipts/          # Test receipt assets
└── tests/                        # Pytest suite
```

---

## Installation & Setup

### 1. Clone & Install Packages
Ensure you have Python 3.10+ installed:
```bash
# Install python packages
pip install -r requirements.txt
```

### 2. Configure Environment (`.env`)
Copy `.env.example` to `.env` and adjust variables:
```ini
OCR_PROVIDER=tesseract
DB_PATH=data/receipts.db
EXPORT_DIR=data/exports/
LOG_LEVEL=INFO
```

### 3. Install System Dependencies (Optional)
System binaries are only required if you use OCR for scanned images/PDFs:

#### For Tesseract OCR (Local processing)
- **Windows**: Download and install Tesseract from [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki). Add the installation path (typically `C:\Program Files\Tesseract-OCR`) to your system PATH.
- **macOS**: `brew install tesseract`
- **Linux**: `sudo apt install tesseract-ocr`

#### For scanned PDFs (rendering PDF to images)
- **Windows/macOS/Linux**: Requires `poppler` to render PDF pages to images. For Windows, download binaries from [Poppler for Windows](http://blog.alivate.com.au/poppler-windows/) and add the `bin` directory to your system PATH.

*Note: Digital PDFs (with selectable text) do NOT require Tesseract or Poppler.*

---

## Usage Guide

First, initialize the SQLite database:
```bash
python -m cli.main init-db
```

### Generate Test Assets
A utility script is included to generate mock receipts (a Starbucks image, a scanned AWS PDF, and a digital AWS PDF):
```bash
python data/sample_receipts/generate_samples.py
python data/sample_receipts/generate_digital.py
```

### 1. Parse a Receipt or Invoice
To parse a single file:
```bash
python -m cli.main parse data/sample_receipts/aws_invoice_digital.pdf
```

To parse an entire directory:
```bash
python -m cli.main parse data/sample_receipts/
```

Options:
- `--provider [tesseract|openai|google]`: Override OCR provider.
- `--output [table|json]`: Toggle output print format.
- `--no-save`: Do not write parsed results to database.

### 2. List Parsed Receipts
```bash
python -m cli.main list
```

Filters:
```bash
python -m cli.main list --category "Software & SaaS" --from-date "2026-06-01" --to-date "2026-06-10" --limit 5
```

### 3. Show Details of a Record (JSON)
```bash
python -m cli.main show 1
```

### 4. Export to CSV
Export database records to a timestamped CSV sheet:
```bash
python -m cli.main export
```
Or specify a custom destination path:
```bash
python -m cli.main export --output my_receipts.csv
```

### 5. Delete a Record
```bash
python -m cli.main delete 1
```

---

## Running Tests
Run the standard pytest suite (which uses isolated database mocks and stubs OCR libraries so they run without system binaries):
```bash
python -m pytest
```
