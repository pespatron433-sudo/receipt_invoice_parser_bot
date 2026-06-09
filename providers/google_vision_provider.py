from PIL import Image
from providers.base import BaseOCRProvider

class GoogleVisionProvider(BaseOCRProvider):
    """Google Cloud Vision OCR provider stub (to be fully implemented in v2)."""
    
    def __init__(self, credentials_path: str | None = None):
        self.credentials_path = credentials_path
        
    def extract_text(self, image: Image.Image) -> str:
        raise NotImplementedError(
            "Google Cloud Vision provider is planned for v2.\n"
            "To use it, upgrade to v2 or switch your OCR_PROVIDER to 'tesseract' in .env."
        )
