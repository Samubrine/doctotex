import pytest
from doctotex.parser.chunker import chunk_document


def test_chunking_logic(tmp_path):
    # Mocking docx behavior or creating a simple mock document is complex in code snippet.
    # We will test the string grouping logic instead.
    from doctotex.parser.chunker import _group_elements
    elements = ["This is a test. "] * 100  # 4 words per element, 400 words total
    chunks = _group_elements(elements, max_words=200)
    assert len(chunks) == 2
