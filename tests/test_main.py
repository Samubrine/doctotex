from doctotex.main import convert_document

def test_convert_document_skeleton():
    # Just checking imports and function signature
    assert callable(convert_document)


from unittest.mock import patch

def test_convert_document_raises_on_compile_failure(tmp_path):
    with patch("doctotex.main.chunk_document", return_value=[]):
        with patch("doctotex.main.compile_latex", return_value=False):
            import pytest
            with pytest.raises(RuntimeError):
                convert_document("fake.docx", str(tmp_path))
