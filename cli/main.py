import sys
import json
import logging
from pathlib import Path
from datetime import datetime
import click

from config import settings
from core.extractor import process_file
from storage.database import init_db, save_record, list_records, get_record, delete_record
from export.csv_exporter import export_to_csv
from storage.models import ReceiptRecord

# Configure logging based on settings
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("cli")

def format_receipt_table(records: list[ReceiptRecord]) -> str:
    """Format a list of records as a text-based grid table."""
    if not records:
        return "No records found."
        
    headers = ["ID", "Vendor", "Date", "Total", "Curr", "VAT", "Category", "Filename"]
    
    # Extract data as string rows
    rows = []
    for r in records:
        rows.append([
            str(r.id if r.id is not None else ""),
            r.vendor or "Unknown",
            r.date or "N/A",
            f"{r.total_amount:.2f}" if r.total_amount is not None else "N/A",
            r.currency or "",
            f"{r.vat_amount:.2f}" if r.vat_amount is not None else "N/A",
            r.category or "General",
            r.filename
        ])
        
    # Calculate column widths
    widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(val))
            
    # Format rows
    border = "+" + "+".join(["-" * (w + 2) for w in widths]) + "+"
    header_row = "|" + "|".join([f" {h:<{widths[i]}} " for i, h in enumerate(headers)]) + "|"
    
    result = [border, header_row, border]
    for row in rows:
        formatted_row = "|" + "|".join([f" {val:<{widths[i]}} " for i, val in enumerate(row)]) + "|"
        result.append(formatted_row)
    result.append(border)
    
    return "\n".join(result)

@click.group()
def cli():
    """Receipt & Invoice Parser Bot CLI tool."""
    pass

@cli.command("init-db")
def cmd_init_db():
    """Initialize the SQLite database schema."""
    click.echo("Initializing database...")
    try:
        init_db()
        click.echo(f"Successfully initialized database at: {settings.DB_PATH}")
    except Exception as e:
        click.echo(f"Error initializing database: {e}", err=True)
        sys.exit(1)

@cli.command("parse")
@click.argument("file_or_dir", type=click.Path(exists=True, file_okay=True, dir_okay=True))
@click.option("--provider", type=click.Choice(["tesseract", "openai", "google"]), help="Override the default OCR provider.")
@click.option("--output", type=click.Choice(["json", "table"]), default="table", help="Output display format.")
@click.option("--save/--no-save", default=True, help="Save parsed receipt to local database.")
def cmd_parse(file_or_dir, provider, output, save):
    """
    Parse a single invoice/receipt file or a directory of files.
    """
    path = Path(file_or_dir)
    targets = []
    
    # Collect target files
    if path.is_dir():
        supported_suffixes = {'.jpg', '.jpeg', '.png', '.webp', '.tiff', '.bmp', '.pdf'}
        for f in path.iterdir():
            if f.suffix.lower() in supported_suffixes:
                targets.append(f)
        if not targets:
            click.echo(f"No supported files found in directory: {file_or_dir}")
            return
    else:
        targets.append(path)
        
    # Initialize DB if saving
    if save:
        init_db()
        
    records = []
    
    click.echo(f"Found {len(targets)} file(s) to process.")
    for t in targets:
        click.echo(f"Processing: {t.name} ...")
        try:
            record = process_file(t, provider_override=provider)
            records.append(record)
            
            if save:
                record_id = save_record(record)
                record.id = record_id
                click.echo(f"  -> Saved to database as ID: {record_id}")
                
            # Display results
            if output == "json":
                click.echo(record.to_json())
            else:
                click.echo("\n--- Extraction Summary ---")
                click.echo(f"  Vendor:       {record.vendor or 'Unknown'}")
                click.echo(f"  Date:         {record.date or 'N/A'}")
                click.echo(f"  Total Amount: {record.total_amount} {record.currency or ''}")
                click.echo(f"  VAT Amount:   {record.vat_amount or 'N/A'}")
                click.echo(f"  Category:     {record.category or 'General'}")
                click.echo(f"  Line Items:   {len(record.line_items)} item(s)")
                for item in record.line_items:
                    click.echo(f"    - {item.get('description')} (qty {item.get('qty')}): {item.get('price')}")
                click.echo("--------------------------\n")
                
        except Exception as e:
            click.echo(f"  [ERROR] Failed to process {t.name}: {e}", err=True)
            logger.exception(f"Failed parsing {t}")
            
    if len(records) > 1 and output == "table":
        click.echo("\n--- All Processed Files ---")
        click.echo(format_receipt_table(records))

@cli.command("list")
@click.option("--limit", type=int, help="Show last N records.")
@click.option("--category", type=str, help="Filter records by category.")
@click.option("--from-date", type=str, help="Filter records starting from YYYY-MM-DD.")
@click.option("--to-date", type=str, help="Filter records ending at YYYY-MM-DD.")
def cmd_list(limit, category, from_date, to_date):
    """List parsed receipts stored in the database."""
    try:
        records = list_records(limit=limit, category=category, from_date=from_date, to_date=to_date)
        click.echo(format_receipt_table(records))
    except Exception as e:
        click.echo(f"Error querying database: {e}", err=True)

@cli.command("show")
@click.argument("record_id", type=int)
def cmd_show(record_id):
    """Show details of a specific receipt record."""
    record = get_record(record_id)
    if not record:
        click.echo(f"No record found with ID: {record_id}", err=True)
        sys.exit(1)
        
    click.echo(record.to_json())

@cli.command("delete")
@click.argument("record_id", type=int)
def cmd_delete(record_id):
    """Delete a receipt record from the database."""
    if click.confirm(f"Are you sure you want to delete receipt record #{record_id}?"):
        deleted = delete_record(record_id)
        if deleted:
            click.echo(f"Deleted record ID: {record_id}")
        else:
            click.echo(f"No record found with ID: {record_id} to delete.", err=True)

@cli.command("export")
@click.option("--output", type=click.Path(), help="Custom output CSV file path.")
@click.option("--from-date", type=str, help="Filter starting from YYYY-MM-DD.")
@click.option("--to-date", type=str, help="Filter ending at YYYY-MM-DD.")
def cmd_export(output, from_date, to_date):
    """Export receipt records to a CSV file."""
    try:
        records = list_records(from_date=from_date, to_date=to_date)
        if not records:
            click.echo("No records found to export.")
            return
            
        export_path = export_to_csv(records, output_path=output)
        click.echo(f"Successfully exported {len(records)} records to CSV:")
        click.echo(f"  {export_path}")
    except Exception as e:
        click.echo(f"Error exporting records: {e}", err=True)

if __name__ == "__main__":
    cli()
