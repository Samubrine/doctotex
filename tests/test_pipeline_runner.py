from doctotex.pipeline.runner import run_pipeline
from doctotex.config import DoctotexConfig
from unittest.mock import patch, MagicMock

@patch("doctotex.pipeline.runner.chunk_document")
@patch("doctotex.pipeline.runner.translate_chunk")
@patch("doctotex.pipeline.runner.compile_with_repair")
def test_run_pipeline_auto(mock_compile, mock_translate, mock_chunk, tmp_path):
    mock_chunk.return_value = ["chunk 1", "chunk 2"]
    mock_translate.side_effect = ["latex 1", "latex 2"]
    mock_compile.return_value = True
    
    config = DoctotexConfig(mode="auto", template="article")
    output_dir = str(tmp_path)
    
    success = run_pipeline("dummy.docx", output_dir, config)
    
    assert success is True
    assert mock_translate.call_count == 2
    mock_compile.assert_called_once()
