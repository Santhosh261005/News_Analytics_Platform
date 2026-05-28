from docx import Document

def read_docx(file_path):
    doc = Document(file_path)
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text:
            print(f"P{i}: {text}")
            
    print("\n--- HEADINGS ---")
    for para in doc.paragraphs:
        if para.style.name.startswith('Heading'):
            print(f"{para.style.name}: {para.text}")

if __name__ == "__main__":
    read_docx("KafkaSampleReport.docx")
