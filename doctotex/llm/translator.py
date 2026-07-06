import json
import re
import os
from typing import Callable

from doctotex.core.state import TranslationState
from doctotex.llm.client import LLMClient
from doctotex.llm.prompts import build_translation_prompt, SYSTEM_PROMPT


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
    # Use backward compatible wrapper if provided
    if client_wrapper is not None:
        return client_wrapper(chunk, state)
        
    # Use our builtin LLMClient
    prompt = build_translation_prompt(chunk, state)
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is required if no client_wrapper is provided")
        
    client = LLMClient(api_key=api_key)
    response_text = client.complete(
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
        
        model=os.environ.get("LLM_MODEL", "gpt-4o-mini"),
        temperature=0.0
    )
    
    return parse_llm_response(response_text, state)
