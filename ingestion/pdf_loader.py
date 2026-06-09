import logging
from pathlib import Path
from PIL import Image
from ingestion.image_loader import calculate_file_hash

logger = logging.getLogger(__name__)

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    import pdf2image
except ImportError:
    pdf2image = None

def load_pdf(file_path: Path | str) -> tuple[str, list[Image.Image], str]:
    """
    Ingests a PDF file.
    
    1. Computes the SHA-256 hash.
    2. Tries to extract digital text using pdfplumber.
    3. If digital text is extracted, returns: (extracted_text, [], file_hash)
    4. If no digital text is found, tries to convert PDF pages to PIL Images using pdf2image
       for subsequent OCR processing. Returns: ("", list_of_images, file_hash)
       
    Raises FileNotFoundError if the file doesn't exist.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {file_path}")
        
    file_hash = calculate_file_hash(path)
    
    extracted_text = ""
    images = []
    
    # 1. Attempt digital text extraction with pdfplumber
    if pdfplumber is None:
        logger.warning("pdfplumber is not installed; skipping digital PDF text extraction.")
    else:
        try:
            with pdfplumber.open(path) as pdf:
                page_texts = []
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text()
                    if text:
                        page_texts.append(f"--- Page {i+1} ---\n{text}")
                extracted_text = "\n\n".join(page_texts).strip()
        except Exception as e:
            logger.warning(f"Error during digital PDF text extraction: {e}")
        
    # 2. If text was extracted, return it
    if extracted_text:
        logger.info(f"Successfully extracted digital text from PDF: {path.name}")
        return extracted_text, [], file_hash
        
    # 3. Fallback to pdf2image (scanned PDF conversion to images)
    logger.info(f"No digital text found in PDF: {path.name}. Falling back to page rendering (OCR mode)...")
    if pdf2image is None:
        logger.warning("pdf2image is not installed. Cannot perform OCR on scanned PDF.")
        raise ValueError("pdf2image is not installed. Scanned PDF cannot be parsed.")
        
    try:
        # pdf2image.convert_from_path can fail if poppler is not installed/in PATH
        images = pdf2image.convert_from_path(path)
    except Exception as e:
        error_msg = str(e)
        if "poppler" in error_msg.lower() or "pdfinfo" in error_msg.lower():
            raise RuntimeError(
                "Poppler is required to convert scanned PDFs to images. "
                "Please install Poppler (e.g. via 'conda install -c conda-forge poppler' "
                "or download Windows binaries from http://blog.alivate.com.au/poppler-windows/ "
                "and add to PATH)."
            ) from e
        raise ValueError(f"Failed to convert scanned PDF to images: {e}") from e
        
    if not images:
        raise ValueError(f"No pages could be extracted from PDF: {file_path}")
        
    return "", images, file_hash
