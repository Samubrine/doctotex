import docx
from docx.document import Document as _Document
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from docx.table import Table
from docx.text.paragraph import Paragraph

def _iter_block_items(parent):
    """Yield each paragraph and table child within *parent*, in document order."""
    if isinstance(parent, _Document):
        parent_elm = parent.element.body
    else:
        raise ValueError("Unsupported parent type")
        
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)

def _group_elements(elements: list[str], max_words: int = 1000) -> list[str]:
    chunks = []
    current_chunk = []
    current_word_count = 0

    for element in elements:
        word_count = len(element.split())
        if current_word_count + word_count > max_words and current_chunk:
            chunks.append("".join(current_chunk))
            current_chunk = [element]
            current_word_count = word_count
        else:
            current_chunk.append(element)
            current_word_count += word_count

    if current_chunk:
        chunks.append("".join(current_chunk))
    return chunks

def extract_table_text(table: Table) -> str:
    """Convert a docx table to a markdown-like text representation."""
    lines = []
    for row in table.rows:
        row_data = [cell.text.strip().replace("\n", " ") for cell in row.cells]
        lines.append(" | ".join(row_data))
    return "[TABLE]\n" + "\n".join(lines) + "\n[/TABLE]\n"

def chunk_document(doc_path: str, max_words: int = 1000) -> list[str]:
    doc = docx.Document(doc_path)
    elements_text = []
    
    for block in _iter_block_items(doc):
        if isinstance(block, Paragraph):
            if block.text.strip():
                # Detect images (very basic detection via graphicData in XML)
                if "graphicData" in block._element.xml:
                    elements_text.append("[IMAGE PLACEHOLDER]\n")
                elements_text.append(block.text + "\n")
        elif isinstance(block, Table):
            elements_text.append(extract_table_text(block))
            
    return _group_elements(elements_text, max_words)
