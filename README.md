# Receipt Invoice Parser Bot (MVP)

A legal, local-first small-business automation tool designed to extract structured accounting data from receipt and invoice images or PDFs, save them to a local database, and export them for spreadsheet ingestion.

---

## Portfolio Description
*Receipt Invoice Parser Bot is a lightweight, local-first small-business automation tool that streamlines expense management and bookkeeping. By integrating digital PDF extraction with optical character recognition (OCR) fallback, it automatically ingests receipts and invoices, parses critical accounting fields, and categorizes transactions. The system operates entirely on the user's local machine, storing data in an SQLite database and exporting reports to CSV to interface seamlessly with existing accounting systems. This MVP demonstrates an efficient, privacy-preserving pipeline that reduces manual data entry for small business operations without relying on cloud services.*

---

## What the MVP Can Do Now
- **Dual Ingestion**: Processes receipt images (`.png`, `.jpg`, `.jpeg`, `.webp`, `.tiff`, `.bmp`) and PDF documents.
- **Smart PDF Extraction**: Automatically extracts selectable text digitally from text-based PDFs. If a PDF is scanned or image-only, it falls back to rendering page images and running OCR.
- **Data Parsing Engine**: Extracts key accounting fields using heuristic patterns (Vendor name, Transaction date, Total amount, Currency, and Tax/VAT if visible).
- **Line Item Extraction**: Discovers and extracts individual line items, quantifying prices and counts.
- **Expense Categorization**: Suggests tax categories (Meals, Travel, Software, Utilities, etc.) based on keyword heuristics.
- **Local DB with Deduplication**: Saves records to a local SQLite database, using SHA-256 file hashing to update existing entries instead of inserting duplicates.
- **CSV & JSON Export**: Exports database entries to clean CSV sheets or outputs records directly to the terminal as pretty-printed JSON.

---

## What It Cannot Do Yet (Future Scope)
- **AI Vision Providers**: Swappable integration with OpenAI GPT-4o or Google Vision APIs is stubbed but not yet live.
- **Multi-page Scanned PDF OCR**: Fallback OCR runs on the first page of images (or stubs multi-page OCR for v2).
- **Telegram Bot Integration**: A Telegram user interface handler is stubbed out for later deployment.
- **Exchange Rates**: Currency conversion to a base currency (e.g. converting EUR receipts to USD values).
- **Interactive Correction**: Modifying incorrect database values directly through the CLI without SQL edits.

---

## Safety & Privacy Note
This tool is built with a **privacy-first, offline architecture**.
- **No Cloud Uploads**: Receipts, text, and database files never leave your system (when using the default local Tesseract OCR).
- **Safe Data Storage**: Does not capture, process, or store payment card details, passwords, API keys, or credentials.
- **Git Safety**: Critical configuration files (`.env`) and database logs (`data/*.db`, `data/exports/`) are explicitly ignored in `.gitignore` to prevent accidental public disclosure.

---

## Windows PowerShell Setup

Run the following commands in an elevated PowerShell session (as Administrator) to set up the project:

### 1. Install System Dependencies (Using Chocolatey or manual download)
To process images and scanned PDFs via Tesseract OCR, install the system binaries:

```powershell
# Optional: Install Tesseract and Poppler via Chocolatey if installed
choco install tesseract poppler

# Otherwise, download manual installers:
# Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki
# Poppler: http://blog.alivate.com.au/poppler-windows/
```

*Note: You must add the directories of `tesseract.exe` and Poppler's `pdftoppm.exe` to your Windows environment PATH.*

### 2. Scaffold and Install Python Virtual Environment
Navigate to the project directory and run:

```powershell
# Create virtual environment
python -m venv .venv

# Enable script execution in PowerShell (if disabled)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process

# Activate the virtual environment
.venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
pip install reportlab
```

### 3. Setup Configuration
```powershell
# Copy the example env to active env
Copy-Item .env.example .env
```

---

## Quick Start Demo Commands

Once the environment is activated, initialize the database and run the parser:

```powershell
# 1. Initialize the SQLite database
python -m cli.main init-db

# 2. Generate sample receipts (digital PDF, image, and scanned PDF)
python data/sample_receipts/generate_samples.py
python data/sample_receipts/generate_digital.py

# 3. Parse the digital invoice
python -m cli.main parse data/sample_receipts/aws_invoice_digital.pdf

# 4. List parsed receipts
python -m cli.main list

# 5. Export results to CSV
python -m cli.main export
```
For a step-by-step walkthrough of the presentation demo, see the [Demo Guide](file:///C:/AiProject/receipt_invoice_parser_bot/docs/DEMO_GUIDE.md).
