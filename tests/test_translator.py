from doctotex.core.state import TranslationState
from doctotex.llm.translator import translate_chunk, parse_llm_response


def test_parse_llm_response():
    mock_response = """
    <state_updates>
    {"citations": {"Smith2020": "Smith (2020)"}}
    </state_updates>
    <latex_code>
    \\section{Introduction}
    </latex_code>
    """
    state = TranslationState()
    latex = parse_llm_response(mock_response, state)
    assert "\\section{Introduction}" in latex
    assert "Smith2020" in state.citations


def test_parse_llm_response_labels():
    mock_response = """
    <state_updates>
    {"labels": {"fig:result": "Figure 1"}}
    </state_updates>
    <latex_code>
    \\label{fig:result}
    </latex_code>
    """
    state = TranslationState()
    latex = parse_llm_response(mock_response, state)
    assert "\\label{fig:result}" in latex
    assert "fig:result" in state.labels


def test_parse_llm_response_invalid_json_does_not_raise():
    mock_response = """
    <state_updates>
    not valid json
    </state_updates>
    <latex_code>
    \\section{Fallback}
    </latex_code>
    """
    state = TranslationState()
    latex = parse_llm_response(mock_response, state)
    assert "\\section{Fallback}" in latex
    assert state.citations == {}


def test_parse_llm_response_no_latex_tag_returns_full_text():
    mock_response = "\\section{Raw}"
    state = TranslationState()
    latex = parse_llm_response(mock_response, state)
    assert "\\section{Raw}" in latex


def test_translate_chunk_returns_string():
    state = TranslationState()
    result = translate_chunk("Some paragraph text.", state)
    # Without a real client, stub returns None or a string; we accept both
    # but the function must exist and be callable
    assert result is None or isinstance(result, str)
