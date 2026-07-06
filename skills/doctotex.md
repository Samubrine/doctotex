# doctotex — Convert DOCX to LaTeX

Convert a `.docx` file to publication-ready LaTeX with automatic citation detection, figure/table labeling, and PDF compilation. Uses a sliding-window strategy to process large documents chunk by chunk.

## When to Use

When the user provides a `.docx` file and wants LaTeX or PDF output. Supports academic templates (NeurIPS, ICLR, IEEE, ACM) and standard document classes.

## Prerequisites

The `doctotex` package must be accessible from `D:/Playground/doctotex`. Ensure `python-docx` is installed (`pip install python-docx`). A LaTeX distribution (`pdflatex` or `xelatex`) must be on PATH for PDF compilation.

## Quick Start

For a simple conversion where the agent IS the LLM doing the translation:

```python
import sys
sys.path.insert(0, "D:/Playground/doctotex")

import os
from doctotex.parser.chunker import chunk_document
from doctotex.core.state import TranslationState
from doctotex.llm.translator import parse_llm_response
from doctotex.compiler.latex_runner import compile_latex

docx_path = "INPUT.docx"       # <-- replace
output_dir = "output/"         # <-- replace
template = "article"           # or: neurips_2026, iclr_2026, etc.

os.makedirs(output_dir, exist_ok=True)
chunks = chunk_document(docx_path, max_words=1000)
state = TranslationState()
```

Then process each chunk sequentially (see Chunk Translation below).

## Chunk Translation

For each chunk, the agent translates the text to LaTeX and returns a structured response. The agent must output two XML blocks:

### Response Format

```
<state_updates>
{"citations": {"key": "Full reference text"}, "labels": {"fig:name": "Caption text"}}
</state_updates>
<latex_code>
\section{Section Title}
The translated LaTeX content here, using \cite{key} for citations
and \ref{fig:name} for cross-references.
</latex_code>
```

### Translation Rules

1. Map document headings to `\section{}`, `\subsection{}`, `\subsubsection{}`
2. Detect citation patterns like `[1]`, `(Smith 2020)`, `(Smith et al., 2020)` and convert to `\cite{key}`
3. Register each new citation in `state_updates.citations` with the full bibliographic text
4. Convert tables to `booktabs` format (`\toprule`, `\midrule`, `\bottomrule`)
5. Convert figures to `\begin{figure}...\end{figure}` with `\label{fig:name}` and `\caption{}`
6. Convert inline math to `$...$` and display math to `\begin{equation}...\end{equation}`
7. Escape LaTeX special characters in prose: `%`, `_`, `&`, `#`, `$`, `~`, `^`
8. Preserve list structures as `\begin{itemize}` or `\begin{enumerate}`

### Processing Each Chunk

After the agent generates the response for a chunk, parse it:

```python
latex_snippet = parse_llm_response(agent_response_text, state)
```

This automatically:
- Extracts `<latex_code>` content as the LaTeX snippet
- Merges `<state_updates>` citations/labels into `state`
- Returns `""` safely if tags are missing (no raw prose leaks)

## Assembly and Compilation

After all chunks are processed, assemble and compile:

```python
# Assemble
preamble = "\\documentclass{article}\n\\usepackage{booktabs}\n\\usepackage{amsmath}\n\\usepackage{graphicx}\n\\begin{document}\n"
body = "\n".join(all_latex_snippets)
bib_entries = "\n".join(
    f"% {key}: {ref}" for key, ref in state.citations.items()
)
footer = "\n\\end{document}"
full_latex = preamble + body + "\n\n% References\n" + bib_entries + footer

# Compile (tries pdflatex, falls back to xelatex, 120s timeout each)
success = compile_latex(full_latex, output_dir)
# Output files: output_dir/output.tex, output_dir/output.pdf
```

If `compile_latex` returns `False`, read `output_dir/output.tex` and fix LaTeX syntax errors, then retry.

## State Object Reference

`TranslationState` carries context across chunks:

| Field | Type | Purpose |
|---|---|---|
| `state.citations` | `dict[str, str]` | `{bibtex_key: full_reference_text}` |
| `state.labels` | `dict[str, str]` | `{label_key: caption_or_description}` |
| `state.heading_level` | `int` | Current nesting depth (0=top) |

Pass the accumulated `state.citations` keys as context to each chunk so the agent reuses existing citation keys instead of creating duplicates.

## Token Efficiency

- Chunks are ~1000 words. Each chunk prompt should include only: the chunk text, the list of known citation keys (not full references), and the current heading level.
- Do NOT send the full accumulated LaTeX or full bibliography with each chunk.
- The `state_updates` mechanism means only NEW citations/labels need to be reported per chunk.

## Error Recovery

If compilation fails:
1. Read the `.log` file in `output_dir` for the error line number and message
2. Fix the specific LaTeX syntax error in the `.tex` file
3. Re-run `compile_latex` with the corrected content

Common fixes: unescaped `_` or `&` in prose, mismatched `\begin{}`/`\end{}`, missing `}`.
