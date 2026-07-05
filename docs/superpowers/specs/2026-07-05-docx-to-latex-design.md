# DOCX to LaTeX Converter: Sliding Window Agentic Translation Design

## Overview
An autonomous pipeline to convert `.docx` documents to publication-ready LaTeX (supporting templates like NeurIPS, ICLR, IEEE, ACM) using a sliding-window agentic translation strategy. The design prioritizes token efficiency, contextual continuity, and error correction.

## Architecture

### 1. Document Chunking
* The `.docx` document is parsed using `python-docx`.
* The parser segments the document into a list of logical elements (paragraphs, tables, heading lines, list items).
* Elements are grouped into sequential chunks of ~1,000–1,500 words to fit well within context windows while maintaining layout coherence.

### 2. State-Carrying Pipeline
A global `State` object tracks cross-chunk context to ensure structural continuity:
* **Citation Registry**: Maps document citations (e.g., `[1]`, `(Smith, 2020)`) to BibTeX keys and compiles BibTeX definitions.
* **Label Mappings**: Tracks figures, tables, and equation labels to resolve cross-references correctly (e.g., `\label{fig:results}` -> `\ref{fig:results}`).
* **Document Structure**: Tracks the current heading level and open LaTeX environments (like list items or table environments).

---

## Data Flow & LLM Prompting Strategy

For each chunk:
1. **Load**: Get the current chunk's logical elements.
2. **Context Injection**: Retrieve current global context registries.
3. **Prompt & Call**: Invoke the LLM with a system prompt detailing the translation rules, target template requirements, and current State.
4. **State Extraction**: Parse the LLM's structured XML/JSON response containing:
   * `<state_updates>`: JSON object registering new citations, math labels, or cross-references found in the text.
   * `<latex_code>`: The translated LaTeX string.
5. **Merge**: Update the global state with state updates, and append the LaTeX code to the output.

---

## Specialized Handling

### 1. Bibliography & Citations
* Citation patterns are mapped to `\cite{key}` tags.
* The bibliography section prompts the LLM to generate BibTeX entries which are accumulated in `references.bib`.

### 2. Tables and Equations
* **Tables**: Grid cells are serialized to markdown-style tables, then translated to LaTeX `booktabs` or `tabularx`.
* **Math Equations**: Word OMML/equations are extracted and parsed into LaTeX math environments (`$`, `\begin{equation}`).

---

## Compilation & Error Correction Loop

1. Wrap the completed LaTeX blocks in the target document class skeleton (e.g., `neurips_2026.sty`).
2. Run `pdflatex` or `xelatex` on the output.
3. If errors occur:
   * Parse the compiler log file to identify error locations.
   * Send the failing snippet and compiler error output to the LLM to patch the LaTeX code.
   * Re-run compilation.
