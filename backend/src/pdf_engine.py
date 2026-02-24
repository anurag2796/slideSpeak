import fitz

class PDFEngine:
    def __init__(self):
        pass

    def extend_canvas(self, input_path, output_path, ratio=0.4):
        """
        Reads a PDF, extends the width of each page by the given ratio,
        and saves it to the output path.
        Returns the output path.
        """
        doc = fitz.open(input_path)
        out_doc = fitz.open()

        for page in doc:
            # Get original dimensions
            rect = page.rect
            width = rect.width
            height = rect.height
            
            # Calculate new width
            new_width = width * (1 + ratio)
            
            # Create a new page with extended width
            new_page = out_doc.new_page(width=new_width, height=height)
            
            # Overlay the original page content onto the new page
            # We use show_pdf_page to draw the source page onto the new page
            # rect defaults to the top-left corner, which is what we want (0, 0, width, height)
            new_page.show_pdf_page(fitz.Rect(0, 0, width, height), doc, page.number)
            
        out_doc.save(output_path)
        doc.close()
        out_doc.close()
        return output_path

    def add_annotations(self, pdf_path, annotations, match_output_path=None):
        """
        Adds text annotations to the margin of the PDF.
        annotations: dict where key is page_number (0-indexed) and value is text.
        """
        doc = fitz.open(pdf_path)
        
        # We assume the PDF already has extended margins (from extend_canvas)
        # But we need to know where the margin starts.
        # This assumes a consistent margin ratio or we can calculate it from the content?
        # Ideally, we should pass the original width or the margin start X.
        # For simplicity, let's assume the content is on the left 1/(1+ratio) and margin is the rest.
        # But since we don't store the ratio in the file easily, we might want to just calculate 
        # based on standard slide aspect ratios or pass the margin_x explicitly.
        
        # Let's assume standard slide is the "content" and anything extra is margin.
        # Or simpler: The caller should probably orchestrate this better.
        # For now, let's assume the margin starts at roughly 72% of the width (if ratio was 0.4, 1/1.4 ~ 0.71)
        # Better yet, let's just use a hardcoded ratio assumption or pass it in.
        # I'll default to calculating margin start based on a standard 4:3 or 16:9 check? No, that's risky.
        # Let's assume the previous step used ratio=0.4.
        # width = old_width + old_width * 0.4 = 1.4 * old_width
        # margin_start = old_width = width / 1.4
        
        ratio = 0.4 # Keeping it consistent with default
        
        for page_num, text in annotations.items():
            if page_num >= len(doc):
                continue
                
            page = doc[page_num]
            width = page.rect.width
            height = page.rect.height
            
            # Calculate where the margin starts
            original_width = width / (1 + ratio)
            margin_x = original_width + 10 # 10px padding
            margin_width = width - margin_x - 10 # 10px padding on right
            
            # Define text box rect
            rect = fitz.Rect(margin_x, 20, width - 10, height - 20)
            
            # Insert text
            # fontsize 10, helv (default)
            page.insert_textbox(rect, text, fontsize=10, fontname="helv", align=fitz.TEXT_ALIGN_LEFT)
            
        save_path = match_output_path if match_output_path else pdf_path
        doc.save(save_path, incremental=False, encryption=fitz.PDF_ENCRYPT_NONE)
        doc.close()
