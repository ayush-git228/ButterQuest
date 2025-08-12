import fitz
import re

def extract_topics_with_hours(pdf_path):
    topics = []
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"[PDF Import] Error opening PDF: {e}")
        return topics

    hour_pattern = re.compile(r"(.+?)\s*-\s*(\d+(\.\d+)?)\s*hrs?", re.IGNORECASE)

    for page in doc:
        try:
            text = page.get_text("text")  # type: ignore
        except AttributeError:
            text = page.getText()  # type: ignore

        for line in text.splitlines():
            match = hour_pattern.search(line)
            if match:
                topic_name = match.group(1).strip()
                hours = float(match.group(2))
                topics.append((topic_name, hours))
            else:
                if line.strip():
                    topics.append((line.strip(), 1.0))
    return topics