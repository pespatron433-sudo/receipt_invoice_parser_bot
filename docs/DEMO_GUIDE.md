# Demo Guide: Receipt Invoice Parser Bot MVP

This guide provides a step-by-step script and input/output examples to present the **Receipt Invoice Parser Bot** MVP to stakeholders.

---

## 60-Second Demo Script

### **0:00 - Introduction**
> *"Today, I am demonstrating the Receipt Invoice Parser Bot, a local-first automation tool that helps small businesses extract structured financial data from receipts and invoices without uploading private documents to cloud services."*

### **0:15 - Step 1: Initialize the Database**
Run this command in PowerShell to set up a clean local SQLite store:
```powershell
python -m cli.main init-db
```
> **Narrative:** *"With a single command, we initialize our secure local SQLite database, establishing a clean ledger to track our parsed receipts."*

### **0:25 - Step 2: Generate Demo Assets**
Generate the mock test documents:
```powershell
python data/sample_receipts/generate_samples.py
python data/sample_receipts/generate_digital.py
```
> **Narrative:** *"We generate realistic mock sample documents—including a Starbucks print image and an AWS digital PDF invoice—so we can run a safe demo without revealing sensitive personal or corporate data."*

### **0:35 - Step 3: Ingest and Parse a Digital Invoice**
Parse the generated digital invoice:
```powershell
python -m cli.main parse data/sample_receipts/aws_invoice_digital.pdf
```
> **Narrative:** *"We run the parser on our AWS invoice. The system instantly detects it as a digital PDF, extracts the text without needing external OCR, identifies the vendor, date, currency, total, and individual line items, and stores it in SQLite."*

### **0:45 - Step 4: List Extracted Ledger**
List all entries stored in the database:
```powershell
python -m cli.main list
```
> **Narrative:** *"Our list command outputs a beautifully formatted ASCII table summarizing all processed files directly in the terminal, giving business owners a clear view of their expenses."*

### **0:55 - Step 5: Export to CSV**
Export all data to a spreadsheet-ready sheet:
```powershell
python -m cli.main export
```
> **Narrative:** *"Finally, we export our ledger to CSV. This file is ready to be loaded into Excel or QuickBooks, completing our small-business automation pipeline in under 60 seconds."*

---

## Example Input & Output

Here is the exact data flow mapped when running the parser on the digital invoice sample.

### 1. Raw Text Extracted from PDF (Input)
The digital ingestion layer reads the following select-able characters from [aws_invoice_digital.pdf](file:///C:/AiProject/receipt_invoice_parser_bot/data/sample_receipts/aws_invoice_digital.pdf):

```text
--- Page 1 ---
AMAZON WEB SERVICES
Web Services, Inc.
410 Terry Ave N
Seattle, WA 98109
==================================================
INVOICE
==================================================
Invoice Date: 2026-06-01
Invoice Number: INV-992211
Customer: Small Business Corp
--------------------------------------------------
Description                     Amount
--------------------------------------------------
Amazon EC2 Compute             $150.00
Amazon S3 Storage               $25.50
Amazon RDS Database             $80.00
--------------------------------------------------
Total Net Amount:              $255.50
VAT (0%):                        $0.00
--------------------------------------------------
TOTAL AMOUNT DUE:              $255.50
==================================================
Terms: Net 30 days
```

### 2. Terminal Extraction Summary (Output)
When running the `parse` command, the CLI prints:

```text
Found 1 file(s) to process.
Processing: aws_invoice_digital.pdf ...
Successfully extracted digital text from PDF: aws_invoice_digital.pdf
  -> Saved to database as ID: 1

--- Extraction Summary ---
  Vendor:       AMAZON WEB SERVICES
  Date:         2026-06-01
  Total Amount: 255.5 USD
  VAT Amount:   N/A
  Category:     Software & SaaS
  Line Items:   3 item(s)
    - Amazon EC2 Compute (qty 1): 150.0
    - Amazon S3 Storage (qty 1): 25.5
    - Amazon RDS Database (qty 1): 80.0
--------------------------
```

### 3. Database Show Command (JSON Output)
Querying the database record via `show 1` outputs a structured payload:

```json
{
  "filename": "aws_invoice_digital.pdf",
  "file_hash": "1636df7edab2a3af4a3a7d47b83b55a6bfc34914663c15a5e40dbdc17340bcb0",
  "vendor": "AMAZON WEB SERVICES",
  "date": "2026-06-01",
  "total_amount": 255.5,
  "currency": "USD",
  "vat_amount": null,
  "category": "Software & SaaS",
  "line_items": [
    {
      "description": "Amazon EC2 Compute",
      "qty": 1,
      "price": 150.0
    },
    {
      "description": "Amazon S3 Storage",
      "qty": 1,
      "price": 25.5
    },
    {
      "description": "Amazon RDS Database",
      "qty": 1,
      "price": 80.0
    }
  ],
  "raw_text": "...",
  "provider_used": "digital_pdf",
  "parsed_at": "2026-06-09 16:00:25",
  "id": 1
}
```

### 4. Exported CSV Record (Output Row)
The spreadsheet export contains the following comma-separated data row:

| ID | Filename | File Hash | Vendor | Date | Total Amount | Currency | VAT Amount | Category | Line Items (Count) | Line Items Detail | Provider Used | Parsed At |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | aws_invoice_digital.pdf | 1636df... | AMAZON WEB SERVICES | 2026-06-01 | 255.5 | USD | | Software & SaaS | 3 | Amazon EC2 Compute (x1): 150.0 \| Amazon S3 Storage (x1): 25.5 \| Amazon RDS Database (x1): 80.0 | digital_pdf | 2026-06-09 16:00:25 |
