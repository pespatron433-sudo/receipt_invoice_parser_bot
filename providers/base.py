from abc import ABC, abstractmethod
from PIL import Image

class BaseOCRProvider(ABC):
    """Abstract Base Class for OCR and AI Vision providers."""
    
    @abstractmethod
    def extract_text(self, image: Image.Image) -> str:
        """
        Extract text from a PIL Image.
        
        Args:
            image: A PIL Image object.
            
        Returns:
            The extracted text as a string.
        """
        pass
