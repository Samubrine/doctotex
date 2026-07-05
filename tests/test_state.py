from doctotex.core.state import TranslationState


def test_translation_state_initialization():
    state = TranslationState()
    assert state.citations == {}
    assert state.labels == {}
    assert state.heading_level == 0

    state.add_citation("Smith2020", "Smith, J. (2020)...")
    assert "Smith2020" in state.citations
