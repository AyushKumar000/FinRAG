from pypdf import PdfReader
import re


SECTION_PATTERNS = [
    (r"ITEM\s+1A[\.\:\-\s]", "Risk Factors"),
    (r"ITEM\s+1[\.\:\-\s]", "Business"),
    (r"ITEM\s+2[\.\:\-\s]", "Properties"),
    (r"ITEM\s+3[\.\:\-\s]", "Legal Proceedings"),
    (r"ITEM\s+5[\.\:\-\s]", "Market for Registrant's Common Equity"),
    (r"ITEM\s+6[\.\:\-\s]", "Selected Financial Data"),
    (r"ITEM\s+7A[\.\:\-\s]", "Market Risk"),
    (r"ITEM\s+7[\.\:\-\s]", "Management's Discussion and Analysis"),
    (r"ITEM\s+8[\.\:\-\s]", "Financial Statements"),
    (r"ITEM\s+9A[\.\:\-\s]", "Controls and Procedures"),
]


def clean_text(text):
    text = text.replace("\x00", " ")

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def detect_section(text, current_section=None):

    for pattern, section_name in SECTION_PATTERNS:

        if re.search(pattern, text, re.IGNORECASE):
            return section_name

    return current_section or "Unknown"


def load_pdf(
    file_path,
    company,
    year,
    source_url=None
):

    reader = PdfReader(file_path)

    pages = []

    current_section = "Unknown"

    for page_number, page in enumerate(reader.pages):

        text = page.extract_text()

        if not text:
            continue

        text = clean_text(text)

        current_section = detect_section(
            text,
            current_section
        )

        pages.append({

            "text": text,

            "metadata": {

                "company": company,

                "document_type": "10-K",

                "year": year,

                "page": page_number + 1,

                "section": current_section,

                "source": file_path,

                "source_url": source_url
            }
        })

    return pages