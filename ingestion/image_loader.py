import hashlib
from pathlib import Path
from PIL import Image

SUPPORTED_IMAGE_FORMATS = {'.jpg', '.jpeg', '.png', '.webp', '.tiff', '.bmp'}

def calculate_file_hash(file_path: Path | str) -> str:
    """Calculate the SHA-256 hash of a file."""
    path = Path(file_path)
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def load_image(file_path: Path | str) -> tuple[Image.Image, str]:
    """
    Load an image from disk and return the PIL Image object along with the file's SHA-256 hash.
    Raises ValueError if the image format is not supported or if the file cannot be read.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
        
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_IMAGE_FORMATS:
        raise ValueError(f"Unsupported image format: {suffix}. Supported formats: {SUPPORTED_IMAGE_FORMATS}")
        
    try:
        image = Image.open(path)
        image.verify()  # Verify it's a valid image without loading all pixel data
        
        # Verify closes the file descriptor, so we need to reopen it to return it fully loaded
        image = Image.open(path)
        image.load()  # Load pixel data into memory
        
        file_hash = calculate_file_hash(path)
        return image, file_hash
    except Exception as e:
        raise ValueError(f"Could not load image: {e}") from e
