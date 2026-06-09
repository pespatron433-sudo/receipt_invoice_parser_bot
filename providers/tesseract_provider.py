import logging
from PIL import Image
from providers.base import BaseOCRProvider

logger = logging.getLogger(__name__)

class TesseractProvider(BaseOCRProvider):
    """Local OCR provider using pytesseract (Tesseract OCR)."""
    
    def extract_text(self, image: Image.Image) -> str:
        try:
            import pytesseract
            # Try to run OCR
            text = pytesseract.image_to_string(image)
            return text.strip()
        except ImportError:
            raise RuntimeError(
                "pytesseract package is not installed. Please run 'pip install pytesseract'."
            )
        except Exception as e:
            error_msg = str(e)
            if "not installed or it's not in your PATH" in error_msg or "tesseract" in error_msg.lower():
                raise RuntimeError(
                    "Tesseract-OCR engine is not installed or not added to your system PATH.\n"
                    "Please download and install Tesseract:\n"
                    "  - Windows: https://github.com/UB-Mannheim/tesseract/wiki\n"
                    "  - macOS: brew install tesseract\n"
                    "  - Linux: sudo apt install tesseract-ocr\n"
                    "Then make sure the 'tesseract' command is runnable in your terminal."
                ) from e
            raise ValueError(f"Tesseract OCR extraction failed: {e}") from e
