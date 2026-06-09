import re
import logging
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)

# Currency mapping
CURRENCY_MAP = {
    "$": "USD",
    "€": "EUR",
    "£": "GBP",
    "₪": "ILS",
    "¥": "JPY",
    "zł": "PLN",
    "usd": "USD",
    "eur": "EUR",
    "gbp": "GBP",
    "ils": "ILS",
    "cad": "CAD",
    "aud": "AUD",
    "chf": "CHF"
}

def clean_amount(amount_str: str) -> float | None:
    """Clean a string representation of an amount and convert to float."""
    if not amount_str:
        return None
    # Remove currency symbols and other non-numeric chars except . , -
    cleaned = re.sub(r'[^\d.,\-]', '', amount_str)
    if not cleaned:
        return None
        
    # Handle European format where thousands is dot and decimal is comma (e.g. 1.234,56 or 12,50)
    # If there's a comma and a dot, check which comes last
    if ',' in cleaned and '.' in cleaned:
        comma_idx = cleaned.rfind(',')
        dot_idx = cleaned.rfind('.')
        if comma_idx > dot_idx:
            # dot is thousands, comma is decimal
            cleaned = cleaned.replace('.', '').replace(',', '.')
        else:
            # comma is thousands, dot is decimal
            cleaned = cleaned.replace(',', '')
    elif ',' in cleaned:
        # Check if it has 2 digits after comma - e.g. 12,50 -> 12.50
        parts = cleaned.split(',')
        if len(parts) == 2 and len(parts[1]) == 2:
            cleaned = cleaned.replace(',', '.')
        else:
            # It might be 12,345 (thousands) -> 12345
            cleaned = cleaned.replace(',', '')
            
    try:
        return float(cleaned)
    except ValueError:
        return None

def extract_vendor(text: str) -> str | None:
    """
    Extract vendor name.
    Usually the vendor name is at the top of the receipt.
    We'll take the first few lines of text, ignore headers like "receipt", "invoice",
    dates, phone numbers, website URLs, and choose the first meaningful line.
    """
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines:
        return None
        
    ignore_patterns = [
        r'^tax\s+invoice',
        r'^invoice',
        r'^receipt',
        r'^sales\s+receipt',
        r'^customer\s+receipt',
        r'^date\b',
        r'^tel\b',
        r'^phone\b',
        r'^www\.',
        r'^http',
        r'^---\s*page\s+\d+\s*---', # Page markers from OCR processing
        r'^\d{2}[-/\.]\d{2}[-/\.]\d{2,4}', # Dates
        r'^\d+$', # Only numbers
    ]
    
    for line in lines[:8]:  # Look at the first 8 lines
        is_ignored = False
        for pattern in ignore_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                is_ignored = True
                break
        if not is_ignored and len(line) > 2:
            # Clean up trailing punctuation / garbage
            cleaned = re.sub(r'[*=\-_+:|]+', '', line).strip()
            if cleaned:
                return cleaned
                
    return lines[0] if lines else None

def extract_date(text: str) -> str | None:
    """
    Extract invoice/receipt date and convert to ISO format YYYY-MM-DD.
    Supports formats like DD/MM/YYYY, MM/DD/YYYY, YYYY-MM-DD, and textual dates.
    """
    # Regexes for dates
    date_patterns = [
        # YYYY-MM-DD or YYYY/MM/DD
        r'\b(20[0-9]{2})[-/\.](0[1-9]|1[0-2])[-/\.](0[1-9]|[12][0-9]|3[01])\b',
        # DD-MM-YYYY or DD/MM/YYYY
        r'\b(0[1-9]|[12][0-9]|3[01])[-/\.](0[1-9]|1[0-2])[-/\.](20[0-9]{2}|[0-9]{2})\b',
        # Textual month: e.g. 12 Jan 2026 or January 12, 2026
        r'\b(0[1-9]|[12][0-9]|3[01])\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(20[0-9]{2})\b',
        r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(0[1-9]|[12][0-9]|3[01])\b,?\s+(20[0-9]{2})\b'
    ]
    
    months_map = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
        "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12
    }
    
    for pattern in date_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                # Case 1: YYYY, MM, DD
                if len(match) == 3 and len(match[0]) == 4:
                    year, month, day = int(match[0]), int(match[1]), int(match[2])
                    return f"{year:04d}-{month:02d}-{day:02d}"
                # Case 2: DD, MM, YY/YYYY
                elif len(match) == 3 and len(match[0]) <= 2 and len(match[1]) <= 2:
                    day, month, year_val = int(match[0]), int(match[1]), int(match[2])
                    if year_val < 100:
                        year = 2000 + year_val  # Assume 20xx
                    else:
                        year = year_val
                    return f"{year:04d}-{month:02d}-{day:02d}"
                # Case 3: DD, MonthText, YYYY
                elif len(match) == 3 and match[1].lower()[:3] in months_map:
                    day, month_str, year = int(match[0]), match[1].lower()[:3], int(match[2])
                    month = months_map[month_str]
                    return f"{year:04d}-{month:02d}-{day:02d}"
                # Case 4: MonthText, DD, YYYY
                elif len(match) == 3 and match[0].lower()[:3] in months_map:
                    month_str, day, year = match[0].lower()[:3], int(match[1]), int(match[2])
                    month = months_map[month_str]
                    return f"{year:04d}-{month:02d}-{day:02d}"
            except Exception as e:
                logger.debug(f"Failed parsing date match {match}: {e}")
                continue
                
    # Fallback to current date or None if none found
    return None

def extract_currency(text: str) -> str | None:
    """Detect currency from symbols or text codes."""
    # Search for symbols first
    for symbol, code in CURRENCY_MAP.items():
        if len(symbol) == 1 and symbol in text:
            return code
            
    # Search for codes (word boundary)
    for symbol, code in CURRENCY_MAP.items():
        if len(symbol) > 1 and re.search(rf'\b{symbol}\b', text, re.IGNORECASE):
            return code
            
    return "USD" # Default to USD

def extract_total(text: str) -> float | None:
    """
    Extract total amount from the receipt.
    Find lines with 'total', 'amount due', 'to pay', etc. and extract the numbers on them.
    If multiple, we try to take the largest one that is associated with total.
    """
    total_keywords = [
        r'total',
        r'grand\s*total',
        r'amount\s*due',
        r'to\s*pay',
        r'pay\s*amount',
        r'net\s*total',
        r'netto',
        r'summe',
        r'sum',
        r'brutto'
    ]
    
    candidate_amounts = []
    
    # Process line by line
    for line in text.split('\n'):
        # Check if line matches a total keyword
        has_keyword = False
        for kw in total_keywords:
            if re.search(rf'\b{kw}\b', line, re.IGNORECASE):
                has_keyword = True
                break
                
        if has_keyword:
            # Extract numbers that look like currency or totals: e.g. 12.34 or 1,234.56 or $12.34
            # Look for patterns like \d+[\.,]\d{2}
            numbers = re.findall(r'[$€£₪]?\s*(\d+[\.,]\d{2})\b', line)
            for num in numbers:
                val = clean_amount(num)
                if val is not None:
                    candidate_amounts.append((val, True)) # True means keyword match on same line
                    
            # If no decimals, check for whole numbers
            if not numbers:
                numbers_whole = re.findall(r'[$€£₪]?\s*(\d+)\b', line)
                for num in numbers_whole:
                    val = clean_amount(num)
                    if val is not None and val > 0:
                        candidate_amounts.append((val, True))
                        
    # If no keyword matches, let's look for any amounts at all
    if not candidate_amounts:
        all_prices = re.findall(r'\b(\d+[\.,]\d{2})\b', text)
        for price in all_prices:
            val = clean_amount(price)
            if val is not None:
                candidate_amounts.append((val, False))
                
    if not candidate_amounts:
        return None
        
    # Sort candidates
    # We prefer:
    # 1. Keyword matches
    # 2. Larger values (since total is usually the largest number, but ignore outliers or phone numbers)
    keyword_matches = [amt for amt, is_kw in candidate_amounts if is_kw]
    if keyword_matches:
        # Return the maximum of keyword matches, but filter out obviously wrong values (like years: 2026, or phone numbers)
        # Usually, receipt totals are less than 10,000 unless it's a huge invoice.
        # Let's return the highest keyword match that is not a year (like 2024, 2025, 2026) unless they are the only ones.
        filtered = [x for x in keyword_matches if x not in {2024, 2025, 2026, 2027, 2028, 2029, 2030}]
        if filtered:
            return max(filtered)
        return max(keyword_matches)
        
    non_keyword_matches = [amt for amt, is_kw in candidate_amounts if not is_kw]
    if non_keyword_matches:
        # Without keywords, the total is usually the largest item near the bottom.
        # As a heuristic, let's take the max value under 5000.
        filtered = [x for x in non_keyword_matches if x < 5000]
        if filtered:
            return max(filtered)
        return max(non_keyword_matches)
        
    return None

def extract_vat(text: str) -> float | None:
    """Extract VAT/Tax amount."""
    vat_keywords = [
        r'vat',
        r'tax',
        r'mwst',
        r'iva',
        r'gst',
        r'sales\s*tax',
        r'tax\s*total'
    ]
    
    for line in text.split('\n'):
        # Check if line matches a VAT keyword
        has_keyword = False
        for kw in vat_keywords:
            if re.search(rf'\b{kw}\b', line, re.IGNORECASE):
                # But do NOT match "tax invoice" or "vat registration" as tax amounts
                if re.search(r'invoice|reg|id|number|no\.', line, re.IGNORECASE):
                    continue
                has_keyword = True
                break
                
        if has_keyword:
            numbers = re.findall(r'[$€£₪]?\s*(\d+[\.,]\d{2})\b', line)
            for num in numbers:
                val = clean_amount(num)
                if val is not None and val > 0:
                    return val
    return None

def extract_line_items(text: str) -> list[dict[str, Any]]:
    """
    Best-effort extraction of line items.
    Looks for lines containing item descriptions and prices.
    Typically, line items look like: Description [qty] [price]
    """
    items = []
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # Exclude lines that are obviously totals, headers, metadata
    exclude_keywords = [
        r'total', r'subtotal', r'tax', r'vat', r'mwst', r'iva', r'gst',
        r'invoice', r'receipt', r'cash', r'change', r'card', r'visa',
        r'mastercard', r'amex', r'date', r'tel', r'phone', r'address',
        r'balance', r'payment', r'items\s*sold', r'thank\s*you'
    ]
    
    for line in lines:
        is_excluded = False
        for kw in exclude_keywords:
            if re.search(rf'\b{kw}\b', line, re.IGNORECASE):
                is_excluded = True
                break
                
        if is_excluded:
            continue
            
        # Look for a line containing some text and a decimal number at the end
        # Example: "Coffee Regular   2.50" or "1x Notebook  10.00"
        match = re.search(r'^(.+?)\s+([$€£₪]?\s*\d+[\.,]\d{2})\b', line)
        if match:
            desc = match.group(1).strip()
            price_str = match.group(2)
            price = clean_amount(price_str)
            
            # Clean up description (remove leading/trailing numbers or symbols that look like quantities)
            qty = 1
            qty_match = re.match(r'^(\d+)\s*[xX*]\s+(.+)', desc)
            if qty_match:
                qty = int(qty_match.group(1))
                desc = qty_match.group(2).strip()
            else:
                # Check trailing quantity: e.g. "Item Name 2  5.00"
                qty_match_end = re.search(r'(.+?)\s+(\d+)$', desc)
                if qty_match_end:
                    # Could be item code or quantity. If it's small (<10), assume quantity
                    possible_qty = int(qty_match_end.group(2))
                    if possible_qty < 10:
                        qty = possible_qty
                        desc = qty_match_end.group(1).strip()
            
            # Filter out short or garbage descriptions
            if len(desc) > 2 and price is not None and price > 0:
                # Clean description symbols
                desc = re.sub(r'^[*=\-_+:|]+', '', desc).strip()
                items.append({
                    "description": desc,
                    "qty": qty,
                    "price": price
                })
                
    return items

def parse_raw_text(text: str) -> dict[str, Any]:
    """Parse raw OCR text into structured dictionary fields."""
    vendor = extract_vendor(text)
    date = extract_date(text)
    total = extract_total(text)
    currency = extract_currency(text)
    vat = extract_vat(text)
    line_items = extract_line_items(text)
    
    return {
        "vendor": vendor,
        "date": date,
        "total_amount": total,
        "currency": currency,
        "vat_amount": vat,
        "line_items": line_items,
        "raw_text": text
    }
