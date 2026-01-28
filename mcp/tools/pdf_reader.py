
import argparse
import os
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

def read_pdf_text(pdf_path: str) -> str:
    """
    Extract text from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file.
        
    Returns:
        The extracted text content.
    """
    if PdfReader is None:
        return "Error: pypdf is not installed. Please install it using `pip install pypdf`."
        
    if not os.path.exists(pdf_path):
        return f"Error: PDF file not found at {pdf_path}"
        
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Read text from a PDF file")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    args = parser.parse_args()
    
    print(read_pdf_text(args.pdf_path))
