import pytest
from unittest.mock import patch
from doctotex.main import convert_document

def test_convert_document_success(tmp_path):
    with patch("doctotex.main.run_pipeline", return_value=True):
        convert_document("fake.docx", str(tmp_path))

def test_convert_document_raises_on_compile_failure(tmp_path):
    with patch("doctotex.main.run_pipeline", return_value=False):
        with pytest.raises(RuntimeError, match="compile_latex failed"):
            convert_document("fake.docx", str(tmp_path))
