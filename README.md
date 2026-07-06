# doctotex

Convert `.docx` files to publication-ready LaTeX using a sliding-window agentic translation strategy. Designed to run inside agentic coding environments (Claude Code, Gemini CLI, OpenCode, etc.).

## How It Works

The pipeline splits a Word document into logical chunks (~1000 words each), passes each chunk to an LLM with a shared state object that tracks citations, figure labels, and heading level across chunks, merges the resulting LaTeX snippets, and compiles the result with `pdflatex` (falling back to `xelatex`).

```
.docx → chunks → LLM translation (per chunk, shared state) → merged .tex → pdflatex/xelatex → .pdf
```

## Requirements

- Python 3.11+
- `python-docx` — DOCX parsing
- An LLM client (see [Wiring the LLM](#wiring-the-llm) below)
- `pdflatex` or `xelatex` installed and on your `PATH` (e.g. via [TeX Live](https://tug.org/texlive/) or [MiKTeX](https://miktex.org/))

Install Python dependencies:

```bash
pip install python-docx
```

## Usage

### Python API

```python
from doctotex.main import convert_document

convert_document(
    docx_path="my_paper.docx",
    output_dir="output/"
)
# Output: output/output.tex  output/output.pdf
```

`output_dir` is created automatically if it does not exist. A `RuntimeError` is raised if compilation fails with both engines.

### From an agentic environment

Ask your agent to run:

```python
from doctotex.main import convert_document
convert_document("path/to/doc.docx", "path/to/output")
```

Or drop `doctotex/` into your project and call it from a pipeline stage.

## Wiring the LLM

`translate_chunk` is currently a stub that returns an empty string. To activate real translation, pass a `client_wrapper` callable:

```python
# doctotex/llm/translator.py
def translate_chunk(chunk: str, state: TranslationState, client_wrapper=None) -> str:
    if client_wrapper is None:
        return ""
    response_text = client_wrapper(chunk, state)  # your LLM call here
    return parse_llm_response(response_text, state)
```

Your `client_wrapper` receives the raw chunk text and the current `TranslationState`, and must return a string in this format:

```
<state_updates>
{"citations": {"Smith2020": "Smith, J. (2020). Title. Journal."}, "labels": {"fig:results": "Figure 1"}}
</state_updates>
<latex_code>
\section{Introduction}
This work builds on~\cite{Smith2020}...
</latex_code>
```

- `state_updates` — JSON with new citations or labels discovered in this chunk. Merged into shared state automatically.
- `latex_code` — the translated LaTeX for this chunk only.

If neither tag is present, the chunk produces an empty string (safe — no raw prose leaks into the LaTeX body).

### Example using the Anthropic SDK

```python
import anthropic

client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are a DOCX-to-LaTeX converter. For each chunk of document text you receive:
1. Identify any new citations (e.g. [1], (Smith 2020)) and figures/tables.
2. Output <state_updates> with a JSON object mapping new citation keys to their full reference text,
   and new label keys to their caption text.
3. Output <latex_code> with the LaTeX translation of the chunk.
Target template: article class. Use \\section, \\subsection, \\cite{key}, \\label{fig:...},
\\ref{fig:...}, booktabs tables."""

def my_client_wrapper(chunk: str, state) -> str:
    context = f"Known citations so far: {list(state.citations.keys())}"
    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"{context}\n\n---\n\n{chunk}"}]
    )
    return message.content[0].text

# Then wire it in manually:
import os
from doctotex.parser.chunker import chunk_document
from doctotex.core.state import TranslationState
from doctotex.llm.translator import translate_chunk
from doctotex.compiler.latex_runner import compile_latex

def convert_with_llm(docx_path: str, output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)
    chunks = chunk_document(docx_path)
    state = TranslationState()
    final_latex = "\\documentclass{article}\n\\begin{document}\n"
    for chunk in chunks:
        latex_part = translate_chunk(chunk, state, client_wrapper=my_client_wrapper)
        final_latex += latex_part + "\n"
    final_latex += "\\end{document}"
    success = compile_latex(final_latex, output_dir)
    if not success:
        raise RuntimeError(f"Compilation failed. Check {output_dir}/output.tex for errors.")

convert_with_llm("my_paper.docx", "output/")
```

## Module Reference

| Module | What it does |
|---|---|
| `doctotex.main.convert_document` | Top-level orchestrator — chunk → translate → compile |
| `doctotex.parser.chunker.chunk_document` | Splits `.docx` into ~1000-word text chunks |
| `doctotex.llm.translator.translate_chunk` | Calls your LLM wrapper per chunk, returns LaTeX string |
| `doctotex.llm.translator.parse_llm_response` | Parses `<state_updates>` and `<latex_code>` from LLM response |
| `doctotex.core.state.TranslationState` | Shared state (citations, labels, heading level) across chunks |
| `doctotex.compiler.latex_runner.compile_latex` | Writes `.tex`, runs pdflatex → xelatex fallback, returns bool |

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

15 tests, all passing.

## Limitations

- The LLM translation stub is not wired by default — you must supply a `client_wrapper` (see above).
- The compiled `.tex` uses `\documentclass{article}`. To target a conference template (NeurIPS, ICLR, IEEE, ACM), modify the `final_latex` header in your wrapper or in `main.py` to load the appropriate `.sty` file.
- Bibliography generation (`.bib` file) is handled by the `TranslationState.citations` registry — you will need to write the `.bib` file from `state.citations` after the translation loop completes.
- Tables and OMML equations in the source `.docx` are passed as raw text to the LLM; quality of the LaTeX output depends on your system prompt.
