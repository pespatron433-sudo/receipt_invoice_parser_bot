import json
from dataclasses import dataclass, field, asdict
from typing import Any

@dataclass
class ReceiptRecord:
    filename: str
    file_hash: str
    vendor: str | None = None
    date: str | None = None  # ISO-8601 YYYY-MM-DD
    total_amount: float | None = None
    currency: str | None = None
    vat_amount: float | None = None
    category: str | None = None
    line_items: list[dict[str, Any]] = field(default_factory=list)  # [{"description": str, "qty": int, "price": float}]
    raw_text: str = ""
    provider_used: str = "tesseract"
    parsed_at: str = ""  # ISO-8601 YYYY-MM-DD HH:MM:SS
    id: int | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert the record to a dictionary, serializing nested objects."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert the record to a JSON string."""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
