from doctotex.llm.prompts import build_translation_prompt, SYSTEM_PROMPT
from doctotex.core.state import TranslationState

def test_build_translation_prompt_empty_state():
    state = TranslationState()
    prompt = build_translation_prompt("Hello world", state)
    assert "Current heading depth level: 0" in prompt
    assert "Hello world" in prompt

def test_build_translation_prompt_full_state():
    state = TranslationState(
        citations={"Smith20": "Smith, J. (2020)."},
        labels={"fig:1": "Figure 1"},
        heading_level=2,
        document_context="A paper about machine learning."
    )
    prompt = build_translation_prompt("Hello world", state)
    assert "Document Context:" in prompt
    assert "A paper about machine learning." in prompt
    assert "['Smith20']" in prompt
    assert "['fig:1']" in prompt
    assert "Current heading depth level: 2" in prompt
    assert "Hello world" in prompt
