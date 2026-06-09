import pytest
from core.parser import (
    clean_amount,
    extract_vendor,
    extract_date,
    extract_currency,
    extract_total,
    extract_vat,
    extract_line_items,
    parse_raw_text
)

def test_clean_amount():
    assert clean_amount("12.50") == 12.50
    assert clean_amount("$124.99") == 124.99
    assert clean_amount("€ 1.234,56") == 1234.56
    assert clean_amount("1,250") == 1250.0
    assert clean_amount("  -15.00  ") == -15.00
    assert clean_amount("abc") is None
    assert clean_amount("") is None

def test_extract_vendor():
    text = (
        "STARBUCKS COFFEE\n"
        "Store #12345\n"
        "Date: 2026-06-05\n"
    )
    assert extract_vendor(text) == "STARBUCKS COFFEE"
    
    text_invoice = (
        "TAX INVOICE\n"
        "Amazon Web Services\n"
        "AWS Inc.\n"
    )
    assert extract_vendor(text_invoice) == "Amazon Web Services"
    
    text_empty = "\n\n"
    assert extract_vendor(text_empty) is None

def test_extract_date():
    assert extract_date("Date: 2026-06-05") == "2026-06-05"
    assert extract_date("Transaction Date 15/12/2025") == "2025-12-15"
    assert extract_date("05-06-26") == "2026-06-05"
    assert extract_date("Paid on 12 Jan 2026") == "2026-01-12"
    assert extract_date("January 12, 2026") == "2026-01-12"
    assert extract_date("No date here") is None

def test_extract_currency():
    assert extract_currency("Total: $24.84") == "USD"
    assert extract_currency("Total due: 15.00 €") == "EUR"
    assert extract_currency("Amount: GBP 100") == "GBP"
    assert extract_currency("Total: ₪200.00") == "ILS"
    assert extract_currency("No symbol") == "USD" # Default

def test_extract_total():
    text = (
        "Latte       $4.50\n"
        "Mug        $15.00\n"
        "Subtotal:  $19.50\n"
        "TOTAL:     $21.06\n"
    )
    assert extract_total(text) == 21.06
    
    text_german = (
        "Summe: EUR 120,50\n"
        "MwSt: EUR 19,20\n"
    )
    assert extract_total(text_german) == 120.50
    
    # Check that we ignore year numbers like 2026
    text_year = (
        "Date: 2026-06-05\n"
        "Grand Total: 150.00\n"
    )
    assert extract_total(text_year) == 150.00

def test_extract_vat():
    text = (
        "Subtotal: $20.00\n"
        "Sales Tax: $1.60\n"
        "Total: $21.60\n"
    )
    assert extract_vat(text) == 1.60
    
    text_vat = (
        "VAT Registration: GB12345678\n"
        "VAT (20%): £15.00\n"
    )
    assert extract_vat(text_vat) == 15.00

def test_extract_line_items():
    text = (
        "1x Cafe Latte    $4.50\n"
        "2 * Butter Croissant $7.00\n"
        "Subtotal: $11.50\n"
    )
    items = extract_line_items(text)
    assert len(items) == 2
    assert items[0] == {"description": "Cafe Latte", "qty": 1, "price": 4.50}
    assert items[1] == {"description": "Butter Croissant", "qty": 2, "price": 7.00}
