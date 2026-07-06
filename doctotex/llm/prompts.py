from doctotex.core.state import TranslationState

SYSTEM_PROMPT = r"""You are a DOCX-to-LaTeX converter. For each chunk of document text you receive:
1. Identify any new citations (e.g. [1], (Smith 2020)) and figures/tables.
2. Output <state_updates> with a JSON object mapping new citation keys to their full reference text,
   and new label keys to their caption text.
3. Output <latex_code> with the LaTeX translation of the chunk.
Use \section, \subsection, \cite{key}, \label{fig:...}, \ref{fig:...}, and booktabs tables.
Do not output anything outside of the XML tags. Escape LaTeX special characters in prose."""

def build_translation_prompt(chunk: str, state: TranslationState) -> str:
    context_lines = []
    
    if state.document_context:
        context_lines.append(f"Document Context:\n{state.document_context}\n")
        
    if state.citations:
        citation_keys = list(state.citations.keys())
        context_lines.append(f"Known citations so far: {citation_keys}")
        
    if state.labels:
        label_keys = list(state.labels.keys())
        context_lines.append(f"Known figure/table labels so far: {label_keys}")
        
    context_lines.append(f"Current heading depth level: {state.heading_level}")
    
    context = "\n".join(context_lines)
    
    return f"{context}\n\n---\n\n{chunk}"
