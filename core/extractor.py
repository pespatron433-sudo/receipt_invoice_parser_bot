import logging
from datetime import datetime
from pathlib import Path
from PIL import Image

from config import settings
from ingestion.image_loader import load_image
from ingestion.pdf_loader import load_pdf
from providers import TesseractProvider, OpenAIProvider, GoogleVisionProvider
from providers.base import BaseOCRProvider
from core.parser import parse_raw_text
from core.categorizer import suggest_category
from storage.models import ReceiptRecord

logger = logging.getLogger(__name__)

def get_provider(provider_name: str) -> BaseOCRProvider:
    """Get the OCR/Vision provider instance by name."""
    name = provider_name.lower().strip()
    if name == "tesseract":
        return TesseractProvider()
    elif name == "openai":
        return OpenAIProvider(api_key=settings.OPENAI_API_KEY)
    elif name == "google":
        return GoogleVisionProvider(credentials_path=settings.GOOGLE_APPLICATION_CREDENTIALS)
    else:
        logger.warning(f"Unknown OCR provider '{provider_name}'. Falling back to Tesseract.")
        return TesseractProvider()

def process_file(file_path: Path | str, provider_override: str | None = None) -> ReceiptRecord:
    """
    Orchestrate the extraction pipeline for a receipt or invoice.
    
    1. Detect if image or PDF.
    2. Extract raw text (digital PDF extraction or OCR).
    3. Parse structured data.
    4. Categorize expense.
    5. Return a fully populated ReceiptRecord.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
        
    suffix = path.suffix.lower()
    
    # 1. Determine provider
    provider_name = provider_override or settings.OCR_PROVIDER
    provider = get_provider(provider_name)
    
    raw_text = ""
    file_hash = ""
    images: list[Image.Image] = []
    
    # 2. Ingest and extract text
    if suffix == '.pdf':
        digital_text, pdf_images, file_hash = load_pdf(path)
        if digital_text:
            raw_text = digital_text
            provider_name = "digital_pdf"  # No OCR was needed
        else:
            images = pdf_images
    elif suffix in {'.jpg', '.jpeg', '.png', '.webp', '.tiff', '.bmp'}:
        img, file_hash = load_image(path)
        images = [img]
    else:
        raise ValueError(f"Unsupported file format: {suffix}")
        
    # 3. Perform OCR if we have images (scanned PDF or raw image)
    if images:
        logger.info(f"Performing OCR using provider '{provider_name}' on {len(images)} page(s)...")
        page_texts = []
        for i, img in enumerate(images):
            try:
                text = provider.extract_text(img)
                page_texts.append(f"--- Page {i+1} ---\n{text}")
            except Exception as e:
                logger.error(f"OCR failed on page {i+1}: {e}")
                if len(images) == 1:
                    raise  # Raise if single page fails, otherwise try to partial parse
                    
        raw_text = "\n\n".join(page_texts).strip()
        
    # 4. Parse raw text to structured dictionary
    parsed_data = parse_raw_text(raw_text)
    
    # 5. Suggest category
    category = suggest_category(parsed_data["vendor"], parsed_data["line_items"])
    
    # 6. Construct ReceiptRecord
    record = ReceiptRecord(
        filename=path.name,
        file_hash=file_hash,
        vendor=parsed_data["vendor"],
        date=parsed_data["date"],
        total_amount=parsed_data["total_amount"],
        currency=parsed_data["currency"],
        vat_amount=parsed_data["vat_amount"],
        category=category,
        line_items=parsed_data["line_items"],
        raw_text=raw_text,
        provider_used=provider_name,
        parsed_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    
    return record
