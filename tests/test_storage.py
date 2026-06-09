import pytest
from datetime import datetime
from storage.models import ReceiptRecord
from storage import database

@pytest.fixture(autouse=True)
def setup_test_db(tmp_path, monkeypatch):
    """Isolates the database during tests by using a temp directory."""
    test_db = tmp_path / "test_receipts.db"
    monkeypatch.setattr("storage.database.DB_PATH", test_db)
    monkeypatch.setattr("config.settings.DB_PATH", test_db)
    database.init_db()
    yield

def test_db_init_and_save():
    record = ReceiptRecord(
        filename="test_receipt.png",
        file_hash="abc123hashvalue",
        vendor="Coffee Shop",
        date="2026-06-01",
        total_amount=15.75,
        currency="USD",
        vat_amount=1.25,
        category="Meals & Entertainment",
        line_items=[{"description": "Espresso", "qty": 1, "price": 4.50}],
        raw_text="Coffee Shop\nTotal: $15.75\n",
        provider_used="tesseract",
        parsed_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    
    # Save record
    rec_id = database.save_record(record)
    assert rec_id > 0
    
    # Retrieve record by ID
    retrieved = database.get_record(rec_id)
    assert retrieved is not None
    assert retrieved.vendor == "Coffee Shop"
    assert retrieved.total_amount == 15.75
    assert retrieved.file_hash == "abc123hashvalue"
    assert len(retrieved.line_items) == 1
    assert retrieved.line_items[0]["description"] == "Espresso"

def test_db_duplicate_hash_overwrite():
    # Save first version
    record1 = ReceiptRecord(
        filename="receipt.png",
        file_hash="duplicatehash",
        vendor="Shop A",
        total_amount=10.0,
        parsed_at="2026-06-01 10:00:00"
    )
    id1 = database.save_record(record1)
    
    # Save second version with same hash (should update/overwrite)
    record2 = ReceiptRecord(
        filename="receipt_updated.png",
        file_hash="duplicatehash",
        vendor="Shop B", # changed
        total_amount=12.50, # changed
        parsed_at="2026-06-01 10:05:00"
    )
    id2 = database.save_record(record2)
    
    assert id1 == id2 # ID should remain the same
    
    retrieved = database.get_record(id1)
    assert retrieved.vendor == "Shop B"
    assert retrieved.total_amount == 12.50
    assert retrieved.filename == "receipt_updated.png"

def test_db_list_and_filters():
    rec1 = ReceiptRecord(
        filename="rec1.png",
        file_hash="hash1",
        vendor="Vendor A",
        date="2026-06-01",
        category="Software & SaaS"
    )
    rec2 = ReceiptRecord(
        filename="rec2.png",
        file_hash="hash2",
        vendor="Vendor B",
        date="2026-06-05",
        category="Office Supplies"
    )
    rec3 = ReceiptRecord(
        filename="rec3.png",
        file_hash="hash3",
        vendor="Vendor C",
        date="2026-06-10",
        category="Software & SaaS"
    )
    
    database.save_record(rec1)
    database.save_record(rec2)
    database.save_record(rec3)
    
    # List all
    all_recs = database.list_records()
    assert len(all_recs) == 3
    
    # Filter by category
    software_recs = database.list_records(category="Software & SaaS")
    assert len(software_recs) == 2
    assert software_recs[0].vendor == "Vendor C" # Order should be descending ID
    assert software_recs[1].vendor == "Vendor A"
    
    # Filter by date range
    date_filtered = database.list_records(from_date="2026-06-02", to_date="2026-06-08")
    assert len(date_filtered) == 1
    assert date_filtered[0].vendor == "Vendor B"

def test_db_delete():
    rec = ReceiptRecord(filename="del.png", file_hash="delhash", parsed_at="now")
    rec_id = database.save_record(rec)
    
    assert database.get_record(rec_id) is not None
    
    # Delete
    deleted = database.delete_record(rec_id)
    assert deleted is True
    assert database.get_record(rec_id) is None
    
    # Delete non-existent
    deleted_again = database.delete_record(9999)
    assert deleted_again is False
