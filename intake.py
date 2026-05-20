from pathlib import Path
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
import os

BASE_DIR = Path(__file__).resolve().parent
TESSERACT_DIR = BASE_DIR / "Tesseract-OCR"

pytesseract.pytesseract.tesseract_cmd = str(
    TESSERACT_DIR / "tesseract.exe"
)

os.environ["TESSDATA_PREFIX"] = str(
    TESSERACT_DIR / "tessdata"
)

class Intake:
    def extract_text_with_pdfplumber(self, pdf_path: Path) -> str:

        full_text = ""

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        full_text += text + "\n"

        except Exception as e:
            print(f"[PDFPLUMBER ERROR] {pdf_path.name}: {e}")

        return full_text.strip()

    def extract_text_with_ocr(self, pdf_path: Path) -> str:

        full_text = ""

        base_dir = os.getcwd()

        try:
            images = convert_from_path(
                pdf_path,
                dpi=150,
                poppler_path = os.path.join(base_dir, "poppler-26.02.0", "Library", "bin")
            )

            for page_number, image in enumerate(images, start=1):
                text = pytesseract.image_to_string(image, lang="por")
                full_text += text + "\n"

        except Exception as e:
            print(f"[OCR ERROR] {pdf_path.name}: {e}")

        return full_text.strip()

    def run(self, pdf_path: Path) -> str:
        # tenta extrair com pdfplumber, mas como os documentos são digitalizados, ele não deve conseguir
        text = self.extract_text_with_pdfplumber(pdf_path)

        if len(text) < 100:
            print("→ OCR fallback ativado...")
            # extracao por OCR
            text = self.extract_text_with_ocr(pdf_path)

        return text