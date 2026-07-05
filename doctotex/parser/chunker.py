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


def chunk_document(doc_path: str, max_words: int = 1000) -> list[str]:
    import docx
    doc = docx.Document(doc_path)
    elements = [p.text + "\n" for p in doc.paragraphs if p.text.strip()]
    return _group_elements(elements, max_words)
