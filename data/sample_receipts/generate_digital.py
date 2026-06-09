import sys
from pathlib import Path

def generate_digital_pdf(output_path: Path):
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
    except ImportError:
        print("reportlab is not installed. Cannot generate digital PDF.")
        return False
        
    c = canvas.Canvas(str(output_path), pagesize=letter)
    c.setFont("Helvetica", 10)
    
    # Text lines and coordinates
    lines = [
        ("AMAZON WEB SERVICES", 50, 750, 12, True),
        ("Web Services, Inc.", 50, 735, 10, False),
        ("410 Terry Ave N", 50, 720, 10, False),
        ("Seattle, WA 98109", 50, 705, 10, False),
        ("==================================================", 50, 690, 10, False),
        ("INVOICE", 50, 675, 12, True),
        ("==================================================", 50, 660, 10, False),
        ("Invoice Date: 2026-06-01", 50, 640, 10, False),
        ("Invoice Number: INV-992211", 50, 625, 10, False),
        ("Customer: Small Business Corp", 50, 610, 10, False),
        ("--------------------------------------------------", 50, 595, 10, False),
        ("Description                     Amount", 50, 580, 10, True),
        ("--------------------------------------------------", 50, 565, 10, False),
        ("Amazon EC2 Compute             $150.00", 50, 550, 10, False),
        ("Amazon S3 Storage               $25.50", 50, 535, 10, False),
        ("Amazon RDS Database             $80.00", 50, 520, 10, False),
        ("--------------------------------------------------", 50, 505, 10, False),
        ("Total Net Amount:              $255.50", 50, 485, 10, False),
        ("VAT (0%):                        $0.00", 50, 470, 10, False),
        ("--------------------------------------------------", 50, 455, 10, False),
        ("TOTAL AMOUNT DUE:              $255.50", 50, 435, 10, True),
        ("==================================================", 50, 415, 10, False),
        ("Terms: Net 30 days", 50, 395, 10, False),
    ]
    
    for text, x, y, size, bold in lines:
        if bold:
            c.setFont("Helvetica-Bold", size)
        else:
            c.setFont("Helvetica", size)
        c.drawString(x, y, text)
        
    c.save()
    print(f"Generated digital PDF invoice at: {output_path}")
    return True

if __name__ == "__main__":
    out = Path(__file__).parent / "aws_invoice_digital.pdf"
    generate_digital_pdf(out)
