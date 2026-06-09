import sqlite3
import json
from pathlib import Path
from typing import Any
from config.settings import DB_PATH
from storage.models import ReceiptRecord

def get_db_connection() -> sqlite3.Connection:
    """Establish a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """Initialize the database schema."""
    # Ensure parent directories exist
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS receipts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        file_hash TEXT UNIQUE NOT NULL,
        vendor TEXT,
        date TEXT,
        total_amount REAL,
        currency TEXT,
        vat_amount REAL,
        category TEXT,
        line_items TEXT, -- stored as JSON
        raw_text TEXT,
        provider_used TEXT,
        parsed_at TEXT NOT NULL
    )
    """)
    
    conn.commit()
    conn.close()

def save_record(record: ReceiptRecord) -> int:
    """
    Save a ReceiptRecord to the database.
    If the file_hash already exists, updates the record or raises sqlite3.IntegrityError.
    Returns the record ID.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    line_items_json = json.dumps(record.line_items, ensure_ascii=False)
    
    try:
        cursor.execute("""
        INSERT INTO receipts (
            filename, file_hash, vendor, date, total_amount, currency, 
            vat_amount, category, line_items, raw_text, provider_used, parsed_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.filename,
            record.file_hash,
            record.vendor,
            record.date,
            record.total_amount,
            record.currency,
            record.vat_amount,
            record.category,
            line_items_json,
            record.raw_text,
            record.provider_used,
            record.parsed_at
        ))
        conn.commit()
        record_id = cursor.lastrowid
        assert record_id is not None
    except sqlite3.IntegrityError:
        # Update existing record with this file_hash instead
        cursor.execute("""
        UPDATE receipts SET
            filename = ?, vendor = ?, date = ?, total_amount = ?, currency = ?,
            vat_amount = ?, category = ?, line_items = ?, raw_text = ?, 
            provider_used = ?, parsed_at = ?
        WHERE file_hash = ?
        """, (
            record.filename,
            record.vendor,
            record.date,
            record.total_amount,
            record.currency,
            record.vat_amount,
            record.category,
            line_items_json,
            record.raw_text,
            record.provider_used,
            record.parsed_at,
            record.file_hash
        ))
        conn.commit()
        
        # Get the id of the updated row
        cursor.execute("SELECT id FROM receipts WHERE file_hash = ?", (record.file_hash,))
        row = cursor.fetchone()
        record_id = row['id'] if row else -1
        
    conn.close()
    return record_id

def get_record_by_hash(file_hash: str) -> ReceiptRecord | None:
    """Retrieve a record from the database by its SHA-256 hash."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM receipts WHERE file_hash = ?", (file_hash,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
        
    return _row_to_record(row)

def get_record(record_id: int) -> ReceiptRecord | None:
    """Retrieve a record from the database by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM receipts WHERE id = ?", (record_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
        
    return _row_to_record(row)

def delete_record(record_id: int) -> bool:
    """Delete a record by ID. Returns True if a record was deleted, False otherwise."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM receipts WHERE id = ?", (record_id,))
    conn.commit()
    rows_affected = cursor.rowcount
    conn.close()
    
    return rows_affected > 0

def list_records(
    limit: int | None = None,
    category: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None
) -> list[ReceiptRecord]:
    """
    List records with optional filtering.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM receipts WHERE 1=1"
    params: list[Any] = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
        
    if from_date:
        query += " AND date >= ?"
        params.append(from_date)
        
    if to_date:
        query += " AND date <= ?"
        params.append(to_date)
        
    query += " ORDER BY id DESC"
    
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)
        
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [_row_to_record(row) for row in rows]

def _row_to_record(row: sqlite3.Row) -> ReceiptRecord:
    """Helper to convert a sqlite3.Row to a ReceiptRecord dataclass instance."""
    try:
        line_items = json.loads(row['line_items']) if row['line_items'] else []
    except json.JSONDecodeError:
        line_items = []
        
    return ReceiptRecord(
        id=row['id'],
        filename=row['filename'],
        file_hash=row['file_hash'],
        vendor=row['vendor'],
        date=row['date'],
        total_amount=row['total_amount'],
        currency=row['currency'],
        vat_amount=row['vat_amount'],
        category=row['category'],
        line_items=line_items,
        raw_text=row['raw_text'],
        provider_used=row['provider_used'],
        parsed_at=row['parsed_at']
    )
