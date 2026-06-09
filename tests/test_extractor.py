import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
from core.extractor import process_file
from storage.models import ReceiptRecord

@pytest.fixture
def sample_receipt_path():
    return Path(__file__).parent.parent / "data" / "sample_receipts" / "starbucks_receipt.png"

@pytest.fixture
def sample_pdf_path():
    return Path(__file__).parent.parent / "data" / "sample_receipts" / "aws_invoice.pdf"

@patch("providers.TesseractProvider.extract_text")
def test_process_image_file_with_mock_ocr(mock_extract_text, sample_receipt_path):
    # Configure mock OCR to return a standard Starbucks receipt text
    mock_extract_text.return_value = (
        "      STARBUCKS COFFEE\n"
        "Date: 2026-06-05\n"
        "1x Latte             $4.50\n"
        "Subtotal:           $4.50\n"
        "VAT (8.0%):          $0.36\n"
        "TOTAL:              $4.86\n"
    )
    
    # Process the file
    record = process_file(sample_receipt_path, provider_override="tesseract")
    
    # Assertions
    assert isinstance(record, ReceiptRecord)
    assert record.filename == "starbucks_receipt.png"
    assert record.vendor == "STARBUCKS COFFEE"
    assert record.date == "2026-06-05"
    assert record.total_amount == 4.86
    assert record.vat_amount == 0.36
    assert record.currency == "USD"
    assert record.category == "Meals & Entertainment"
    assert len(record.line_items) == 1
    assert record.line_items[0]["description"] == "Latte"
    assert record.line_items[0]["price"] == 4.50
    assert record.provider_used == "tesseract"
    assert record.file_hash != ""

@patch("providers.TesseractProvider.extract_text")
def test_process_scanned_pdf_file_with_mock_ocr(mock_extract_text, sample_pdf_path):
    # Configure mock OCR
    mock_extract_text.return_value = (
        "AMAZON WEB SERVICES\n"
        "Invoice Date: 2026-06-01\n"
        "Amazon EC2 Compute      $150.00\n"
        "TOTAL AMOUNT DUE:       $150.00\n"
    )
    
    # Mock digital extraction to return empty to force scanned PDF OCR mode
    with patch("ingestion.pdf_loader.pdfplumber") as mock_pdfplumber:
        mock_pdf = MagicMock()
        mock_pdf.pages = []
        mock_pdfplumber.open.return_value.__enter__.return_value = mock_pdf
        
        # ALSO mock pdf2image to prevent Poppler check failure
        with patch("ingestion.pdf_loader.pdf2image") as mock_pdf2image:
            from PIL import Image
            mock_img = Image.new('RGB', (10, 10))
            mock_pdf2image.convert_from_path.return_value = [mock_img]
            
            # Process the file
            record = process_file(sample_pdf_path, provider_override="tesseract")
            
            # Assertions
            assert record.filename == "aws_invoice.pdf"
            assert record.vendor == "AMAZON WEB SERVICES"
            assert record.date == "2026-06-01"
            assert record.total_amount == 150.00
            assert record.category == "Software & SaaS"
            assert record.provider_used == "tesseract"
            assert record.file_hash != ""
