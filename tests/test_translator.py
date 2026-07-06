import pytest
from doctotex.core.state import TranslationState
from doctotex.llm.translator import parse_llm_response, translate_chunk
import os
from unittest.mock import patch

def test_parse_llm_response_extracts_latex():
    state = TranslationState()
    response = "<latex_code>\section{Test}</latex_code>"
    result = parse_llm_response(response, state)
    assert result == "\section{Test}"

def test_parse_llm_response_extracts_state():
    state = TranslationState()
    response = """
    <state_updates>
    {"citations": {"Smith20": "Smith, J. (2020)."}, "labels": {"fig:1": "Figure 1"}}
    </state_updates>
    <latex_code>Hello</latex_code>
    """
    result = parse_llm_response(response, state)
    assert result == "Hello"
    assert state.citations["Smith20"] == "Smith, J. (2020)."
    assert state.labels["fig:1"] == "Figure 1"

def test_parse_llm_response_no_latex_tag():
    state = TranslationState()
    response = "This is just text without tags."
    result = parse_llm_response(response, state)
    assert result == ""

def test_parse_llm_response_invalid_json():
    state = TranslationState()
    response = """
    <state_updates>
    {invalid json
    </state_updates>
    <latex_code>Hello</latex_code>
    """
    result = parse_llm_response(response, state)
    assert result == "Hello"
    assert len(state.citations) == 0

@patch("doctotex.llm.translator.LLMClient")
@patch.dict(os.environ, {"OPENAI_API_KEY": "fake_key"})
def test_translate_chunk_no_wrapper(MockClient):
    # Setup mock
    mock_instance = MockClient.return_value
    mock_instance.chat_completion.return_value = "<latex_code>\section{Test}</latex_code>"
    
    state = TranslationState()
    result = translate_chunk("Some paragraph text.", state)
    
    assert result == "\section{Test}"
    MockClient.assert_called_once_with(api_key="fake_key")
    mock_instance.chat_completion.assert_called_once()
    
def test_translate_chunk_with_wrapper():
    state = TranslationState()
    def fake_wrapper(chunk, state):
        return "FAKE_LATEX"
    result = translate_chunk("Some paragraph text.", state, client_wrapper=fake_wrapper)
    assert result == "FAKE_LATEX"

def test_translate_chunk_missing_key():
    state = TranslationState()
    with patch.dict(os.environ, clear=True):
        with pytest.raises(ValueError, match="OPENAI_API_KEY environment variable is required"):
            translate_chunk("Some paragraph text.", state)
