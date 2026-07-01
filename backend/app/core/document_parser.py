import torch
from typing import Dict, Optional
from pathlib import Path


class DocumentParser:
    """
    Parse uploaded documents thành text.
    Hỗ trợ: PDF (text), images (OCR), CSV, Excel.
    PyTorch dùng cho OCR khi cần.
    """

    def __init__(self):
        self._ocr_model = None
        self._ocr_processor = None

    def parse(self, file_path: str, file_type: str) -> Dict[str, any]:
        """
        Parse file → structured text output.
        """
        path = Path(file_path)

        if file_type in ["csv", "text/csv"]:
            return self._parse_csv(path)
        elif file_type in ["xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"]:
            return self._parse_excel(path)
        elif file_type in ["pdf", "application/pdf"]:
            return self._parse_pdf(path)
        elif file_type in ["png", "jpg", "jpeg", "image/png", "image/jpeg"]:
            return self._parse_image_ocr(path)
        elif file_type in ["geojson", "application/geo+json"]:
            return self._parse_geojson(path)
        else:
            return self._parse_text(path)

    def _parse_csv(self, path: Path) -> Dict:
        import csv
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        return {
            "type": "csv",
            "text": "\n".join([str(row) for row in rows[:50]]),
            "row_count": len(rows),
            "columns": list(rows[0].keys()) if rows else [],
            "data": rows,
        }

    def _parse_excel(self, path: Path) -> Dict:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sheets = {}
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows = []
            for row in ws.iter_rows(values_only=True, max_row=100):
                rows.append([str(cell) if cell is not None else "" for cell in row])
            sheets[sheet_name] = rows
        return {
            "type": "excel",
            "text": "\n".join(["\t".join(row) for rows in sheets.values() for row in rows[:50]]),
            "sheets": sheets,
            "sheet_names": list(sheets.keys()),
        }

    def _parse_image_ocr(self, path: Path) -> Dict:
        """OCR dùng TrOCR (PyTorch) hoặc fallback pytesseract."""
        try:
            return self._pytorch_ocr(path)
        except ImportError as e:
            return {"type": "image_ocr", "text": "", "error": f"ImportError: {str(e)}"}
        except Exception as e:
            return {"type": "image_ocr", "text": "", "error": f"OCR Error: {str(e)}"}

    def _pytorch_ocr(self, path: Path) -> Dict:
        """PyTorch-based OCR với TrOCR."""
        from transformers import TrOCRProcessor, VisionEncoderDecoderModel
        from PIL import Image

        if self._ocr_model is None:
            self._ocr_processor = TrOCRProcessor.from_pretrained(
                "microsoft/trocr-base-printed"
            )
            self._ocr_model = VisionEncoderDecoderModel.from_pretrained(
                "microsoft/trocr-base-printed"
            )
            if torch.cuda.is_available():
                self._ocr_model = self._ocr_model.cuda()
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                self._ocr_model = self._ocr_model.to("mps")

        image = Image.open(path).convert("RGB")
        pixel_values = self._ocr_processor(image, return_tensors="pt").pixel_values

        device = next(self._ocr_model.parameters()).device
        pixel_values = pixel_values.to(device)

        with torch.no_grad():
            generated_ids = self._ocr_model.generate(pixel_values, max_length=512)

        text = self._ocr_processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

        return {
            "type": "image_ocr",
            "text": text,
            "method": "pytorch_trocr",
        }

    def _parse_pdf(self, path: Path) -> Dict:
        """PDF text extraction."""
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            pages_text = [page.get_text() for page in doc]
            return {
                "type": "pdf",
                "text": "\n\n".join(pages_text),
                "page_count": len(pages_text),
            }
        except ImportError:
            return {"type": "pdf", "text": "", "error": "PyMuPDF not installed"}

    def _parse_geojson(self, path: Path) -> Dict:
        import json
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        features = data.get("features", [])
        return {
            "type": "geojson",
            "text": f"GeoJSON with {len(features)} features",
            "feature_count": len(features),
            "data": data,
        }

    def _parse_text(self, path: Path) -> Dict:
        text = path.read_text(encoding="utf-8")
        return {"type": "text", "text": text}


# Singleton
document_parser = DocumentParser()
