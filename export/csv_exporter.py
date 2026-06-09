import csv
import json
from pathlib import Path
from storage.models import ReceiptRecord
from config.settings import EXPORT_DIR

def format_line_items_for_csv(line_items: list[dict]) -> str:
    """Format line items into a compact human-readable string for CSV output."""
    if not line_items:
        return ""
    items_desc = []
    for item in line_items:
        desc = item.get("description", "Unknown")
        qty = item.get("qty", 1)
        price = item.get("price", 0.0)
        items_desc.append(f"{desc} (x{qty}): {price}")
    return " | ".join(items_desc)

def export_to_csv(records: list[ReceiptRecord], output_path: Path | str | None = None) -> Path:
    """
    Export a list of ReceiptRecords to a CSV file.
    Returns the absolute Path of the exported CSV file.
    """
    # Set default output path if none provided
    if output_path is None:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"receipts_export_{Path(EXPORT_DIR).joinpath('dummy').name}" # Just to get a timestamped name or simple default
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = EXPORT_DIR / f"receipts_export_{timestamp}.csv"
    else:
        out_path = Path(output_path)
        # Ensure parent directory exists
        out_path.parent.mkdir(parents=True, exist_ok=True)
        
    headers = [
        "ID", "Filename", "File Hash", "Vendor", "Date", "Total Amount", 
        "Currency", "VAT Amount", "Category", "Line Items (Count)", 
        "Line Items Detail", "Provider Used", "Parsed At"
    ]
    
    with open(out_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for record in records:
            writer.writerow([
                record.id if record.id is not None else "",
                record.filename,
                record.file_hash,
                record.vendor or "",
                record.date or "",
                record.total_amount if record.total_amount is not None else "",
                record.currency or "",
                record.vat_amount if record.vat_amount is not None else "",
                record.category or "",
                len(record.line_items),
                format_line_items_for_csv(record.line_items),
                record.provider_used,
                record.parsed_at
            ])
            
    return out_path
