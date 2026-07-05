import json
import re
from typing import Callable
from doctotex.core.state import TranslationState


def parse_llm_response(response_text: str, state: TranslationState) -> str:
    state_match = re.search(r'<state_updates>(.*?)</state_updates>', response_text, re.DOTALL)
    if state_match:
        try:
            updates = json.loads(state_match.group(1).strip())
            for key, val in updates.get("citations", {}).items():
                state.add_citation(key, val)
            for key, val in updates.get("labels", {}).items():
                state.labels[key] = val
        except json.JSONDecodeError:
            pass  # In a real system, add logging here

    latex_match = re.search(r'<latex_code>(.*?)</latex_code>', response_text, re.DOTALL)
    if latex_match:
        return latex_match.group(1).strip()
    return ""  # Fallback: no <latex_code> tag found; return empty string to avoid injecting raw prose into LaTeX


def translate_chunk(chunk: str, state: TranslationState, client_wrapper: "Callable[..., str] | None" = None) -> str:
    # client_wrapper would be a callable injecting the prompt to the real LLM API
    return ""  # Stubbed for tests
