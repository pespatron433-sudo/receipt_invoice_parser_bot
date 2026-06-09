import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def generate_sample_files():
    # Target directory
    target_dir = Path(__file__).parent
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Generate Starbucks Receipt Image
    # Create a white canvas (300 x 600)
    img_starbucks = Image.new('RGB', (400, 650), color='white')
    d = ImageDraw.Draw(img_starbucks)
    
    # Text to write
    starbucks_text = (
        "      STARBUCKS COFFEE\n"
        "        Store #12345\n"
        "      Seattle, WA 98101\n"
        "==============================\n"
        "Date: 2026-06-05  10:24 AM\n"
        "Receipt #: 998877\n"
        "------------------------------\n"
        "1x Latte             $4.50\n"
        "1x Croissant         $3.50\n"
        "1x Ceramic Mug      $15.00\n"
        "------------------------------\n"
        "Subtotal:           $23.00\n"
        "VAT (8.0%):          $1.84\n"
        "==============================\n"
        "TOTAL:              $24.84\n"
        "==============================\n"
        "Paid: Visa ************1111\n"
        "Thank you for your visit!\n"
    )
    
    # Draw text (using default font)
    # Default font size is small, we'll draw line by line with spacing
    y_offset = 20
    for line in starbucks_text.split('\n'):
        d.text((30, y_offset), line, fill='black')
        y_offset += 24
        
    starbucks_path = target_dir / "starbucks_receipt.png"
    img_starbucks.save(starbucks_path)
    print(f"Generated sample receipt image: {starbucks_path}")
    
    # 2. Generate AWS Invoice PDF (Image saved as PDF)
    img_aws = Image.new('RGB', (500, 700), color='white')
    d_aws = ImageDraw.Draw(img_aws)
    
    aws_text = (
        "AMAZON WEB SERVICES\n"
        "Web Services, Inc.\n"
        "410 Terry Ave N\n"
        "Seattle, WA 98109\n"
        "======================================\n"
        "INVOICE\n"
        "======================================\n"
        "Invoice Date: 2026-06-01\n"
        "Invoice Number: INV-992211\n"
        "Customer: Small Business Corp\n"
        "--------------------------------------\n"
        "Description              Amount\n"
        "--------------------------------------\n"
        "Amazon EC2 Compute      $150.00\n"
        "Amazon S3 Storage        $25.50\n"
        "Amazon RDS Database      $80.00\n"
        "--------------------------------------\n"
        "Total Net Amount:       $255.50\n"
        "VAT (0%):                 $0.00\n"
        "--------------------------------------\n"
        "TOTAL AMOUNT DUE:       $255.50\n"
        "======================================\n"
        "Terms: Net 30 days\n"
    )
    
    y_offset = 30
    for line in aws_text.split('\n'):
        d_aws.text((40, y_offset), line, fill='black')
        y_offset += 24
        
    aws_pdf_path = target_dir / "aws_invoice.pdf"
    # Save image as PDF
    img_aws.save(aws_pdf_path, "PDF")
    print(f"Generated sample invoice PDF: {aws_pdf_path}")

if __name__ == "__main__":
    generate_sample_files()
