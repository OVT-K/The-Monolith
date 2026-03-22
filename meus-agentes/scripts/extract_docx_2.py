import os
from pathlib import Path
from docx import Document

def main():
    docs_dir = Path("C:/Users/u/Desktop/Antigravity projects/04 - Web/Plataformas/The Monolith/Docs_CL")
    txt_dir = Path("C:/Users/u/Desktop/Antigravity projects/04 - Web/Plataformas/The Monolith/txt_docs")
    
    txt_dir.mkdir(parents=True, exist_ok=True)
    
    for f in docs_dir.glob("*.docx"):
        out_path = txt_dir / f"{f.name}.txt"
        if not out_path.exists():
            try:
                doc = Document(f)
                text = "\n".join([p.text for p in doc.paragraphs])
                out_path.write_text(text, encoding="utf-8")
                print(f"Extracted: {f.name}")
            except Exception as e:
                print(f"Error extracting {f.name}: {e}")

if __name__ == "__main__":
    main()
