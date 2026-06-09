from PIL import Image
from providers.base import BaseOCRProvider

class OpenAIProvider(BaseOCRProvider):
    """GPT-4o Vision OCR provider stub (to be fully implemented in v2)."""
    
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key
        
    def extract_text(self, image: Image.Image) -> str:
        raise NotImplementedError(
            "OpenAI GPT-4o Vision provider is planned for v2.\n"
            "To use it, upgrade to v2 or switch your OCR_PROVIDER to 'tesseract' in .env."
        )
