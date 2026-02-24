import fitz
import os
import sys

# Hack to run main from here if needed, or just invoke directly
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.pdf_engine import PDFEngine
from src.transcript_parser import TranscriptParser
from src.aligner import ContentAligner
from main import main as run_pipeline
import argparse
from unittest.mock import patch
import argparse
from unittest.mock import patch

def create_mock_pdf(path):
    doc = fitz.open()
    
    # Page 1: Introduction
    page1 = doc.new_page()
    page1.insert_text((50, 50), "Introduction to Machine Learning", fontsize=20)
    page1.insert_text((50, 100), "Machine learning is a field of inquiry devoted to understanding and building methods that 'learn' - that is, methods that leverage data to improve performance on some set of tasks.", fontsize=12)

    # Page 2: Deep Learning
    page2 = doc.new_page()
    page2.insert_text((50, 50), "Deep Learning", fontsize=20)
    page2.insert_text((50, 100), "Deep learning is part of a broader family of machine learning methods based on artificial neural networks with representation learning.", fontsize=12)
    
    doc.save(path)
    doc.close()

def create_mock_vtt(path):
    content = """WEBVTT

00:00:01.000 --> 00:00:10.000
Welcome everyone. Today we are talking about machine learning. It uses data to improve performance.

00:00:15.000 --> 00:00:25.000
Later on, we will discuss deep learning, which uses neural networks.
"""
    with open(path, "w") as f:
        f.write(content)

def verify():
    # Setup paths
    base_dir = os.path.dirname(__file__)
    pdf_path = os.path.join(base_dir, "mock_slides.pdf")
    vtt_path = os.path.join(base_dir, "mock_transcript.vtt")
    output_path = os.path.join(base_dir, "mock_output.pdf")
    
    print("Generating mock data...")
    create_mock_pdf(pdf_path)
    create_mock_vtt(vtt_path)
    
    print("Running pipeline...")
    # Mock sys.argv
    test_args = ["main.py", pdf_path, vtt_path, "-o", output_path]
    with patch.object(sys, 'argv', test_args):
        run_pipeline()
        
    print("Verifying output...")
    if not os.path.exists(output_path):
        print("FAILURE: Output PDF not created.")
        return

    doc = fitz.open(output_path)
    if len(doc) != 2:
        print(f"FAILURE: Expected 2 pages, got {len(doc)}")
        return
        
    # Check page 1 annotations
    page1_text = doc[0].get_text()
    # We expect "Welcome everyone" to be aligned to page 1 because of "machine learning" keyword overlaps
    if "Welcome everyone" not in page1_text:
        print("FAILURE: Annotation text not found on Page 1")
        print(f"Page 1 Text content:\n{page1_text}")
    else:
        print("SUCCESS: Page 1 annotation found.")

    # Check page 2 annotations
    page2_text = doc[1].get_text()
    if "neural networks" not in page2_text:
         print("FAILURE: Annotation text not found on Page 2")
    else:
         print("SUCCESS: Page 2 annotation found.")

    doc.close()
    
    # Clean up
    # os.remove(pdf_path)
    # os.remove(vtt_path)
    # os.remove(output_path)
    print("Verification Complete.")

if __name__ == "__main__":
    verify()
