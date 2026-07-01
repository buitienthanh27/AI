import os
import sys

# Add backend directory to path if not already there
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.ingestion.detector import FileDetector
from rag.models import SourceType

def run_tests():
    print("--- Testing Phase 2: Ingestion Pipeline ---")
    
    print("\n1. Testing FileDetector extension mapping...")
    assert FileDetector.get_source_type("document.pdf") == SourceType.PDF
    assert FileDetector.get_source_type("photo.png") == SourceType.IMAGE
    assert FileDetector.get_source_type("data.csv") == SourceType.CSV
    print("✓ Extension mapping OK.")

    print("\n2. Testing Parser initialization (Factory Pattern)...")
    pdf_parser = FileDetector.get_parser(SourceType.PDF)
    print(f"✓ PDFParser initialized: {type(pdf_parser).__name__}")

    image_parser = FileDetector.get_parser(SourceType.IMAGE)
    print(f"✓ ImageParser initialized: {type(image_parser).__name__}")
    
    # Verify singleton
    image_parser2 = FileDetector.get_parser(SourceType.IMAGE)
    assert image_parser is image_parser2
    print("✓ Parser Singleton caching verified.")
    
    # Test text cleaning
    from rag.utils.cleaning import clean_text
    raw = "This   is \n\n\n a messy \t text."
    cleaned = clean_text(raw)
    assert cleaned == "This is \n\n a messy \t text."
    print("✓ Text cleaning utility OK.")

    print("\nAll Phase 2 ingestion basic structure tests passed!")

if __name__ == "__main__":
    run_tests()
