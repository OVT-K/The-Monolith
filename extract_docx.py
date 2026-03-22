import zipfile
import xml.etree.ElementTree as ET
import glob
import os

def ext(p):
    try:
        with zipfile.ZipFile(p) as docx:
            xml_content = docx.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            texts = []
            for p_node in tree.iterfind('.//w:p', ns):
                texts.append(''.join([node.text for node in p_node.iterfind('.//w:t', ns) if node.text]))
            return '\n'.join(t for t in texts if t)
    except Exception as e:
        return f"Error with {p}: {e}"

files = glob.glob(r'Docs_CL\*.docx')
files.append(r'agent-workspace-platform-doc.docx')

out_dir = r'txt_docs'
os.makedirs(out_dir, exist_ok=True)

for f in files:
    out_path = os.path.join(out_dir, os.path.basename(f) + '.txt')
    text = ext(f)
    with open(out_path, 'w', encoding='utf-8') as out_f:
        out_f.write(text)
    print(f'Wrote {out_path}')
