# doctotex Autonomous Pipeline — Implementation Plan

## Context

doctotex is currently a skeleton DOCX-to-LaTeX converter with stubbed LLM translation. The user wants it to be fully autonomous — one command converts a .docx to publication-ready LaTeX/PDF — while pausing at key decision points so the user can add context, select templates, and review output. This plan wires a real LLM client, adds HITL intervention, CLI, config, BibTeX generation, compilation error correction, and enhanced document parsing.

## File Structure

```
doctotex/
├── pyproject.toml                          NEW — installable package
├── config.doctotex.example.yaml            NEW — tracked template
├── doctotex/
│   ├── __init__.py                         keep
│   ├── main.py                             MODIFY — thin shim calling pipeline
│   ├── cli.py                              NEW — argparse: convert, init, doctor
│   ├── config.py                           NEW — DoctotexConfig + load_config()
│   ├── core/
│   │   └── state.py                        EXTEND — add document_context, image_placeholders
│   ├── parser/
│   │   └── chunker.py                      REWRITE — add table + image extraction
│   ├── llm/
│   │   ├── client.py                       NEW — stripped copy of ARC's LLMClient
│   │   ├── prompts.py                      NEW — baked system prompt + prompt builder
│   │   └── translator.py                   IMPLEMENT — wire to LLMClient
│   ├── compiler/
│   │   └── latex_runner.py                 REPLACE — add log parsing + error repair loop
│   ├── bib/
│   │   └── writer.py                       NEW — state.citations → .bib file
│   ├── templates/
│   │   └── registry.py                     NEW — copy ARC's ConferenceTemplate
│   ├── hitl/
│   │   ├── session.py                      NEW — 4 intervention points
│   │   └── checkpoint.py                   NEW — file-based IPC (request/response JSON)
│   └── pipeline/
│       └── runner.py                       NEW — 4-stage orchestrator
└── tests/
    ├── (existing 5 test files)             KEEP — zero regressions
    ├── test_client.py                      NEW
    ├── test_bib_writer.py                  NEW
    ├── test_hitl_session.py                NEW
    └── test_pipeline_runner.py             NEW
```

## Build Order (18 tasks across 6 tiers)

### Tier 1 — Foundation (no inter-dependencies)
1. `doctotex/config.py` — DoctotexConfig dataclass + YAML loader
2. `doctotex/llm/client.py` — stripped LLMClient from ARC (stdlib urllib only)
3. `doctotex/templates/registry.py` — copy ARC's ConferenceTemplate + registry
4. `doctotex/bib/writer.py` — write state.citations to .bib
5. `doctotex/core/state.py` — extend with document_context, image_placeholders, chunk_index

### Tier 2 — Depends on Tier 1
6. `doctotex/llm/prompts.py` — SYSTEM_PROMPT + build_translation_prompt()
7. `doctotex/hitl/checkpoint.py` — write_request(), read_response(), wait_for_response()
8. `pyproject.toml` — package metadata + console_scripts entry

### Tier 3 — Core logic
9. `doctotex/parser/chunker.py` — rewrite with table/image extraction (_group_elements preserved)
10. `doctotex/llm/translator.py` — wire translate_chunk to LLMClient (client_wrapper compat kept)
11. `doctotex/compiler/latex_runner.py` — add compile_with_repair, parse_latex_log, fix_common_latex_errors

### Tier 4 — Orchestration layer
12. `doctotex/hitl/session.py` — HITLSession with 4 pause points
13. `doctotex/pipeline/runner.py` — 4-stage pipeline (parse → translate → compile → finalize)

### Tier 5 — Entry points
14. `doctotex/cli.py` — argparse CLI: convert, init, doctor
15. `doctotex/main.py` — update shim to call pipeline with mode=AUTO
16. `config.doctotex.example.yaml` — tracked example config

### Tier 6 — Tests
17. New test files: test_client, test_bib_writer, test_hitl_session, test_pipeline_runner
18. Run full suite — verify 15 existing tests still pass + new tests green

## HITL Intervention Points

| Point | When | User Can |
|---|---|---|
| 1. Before translation | After chunking, before LLM calls | Add document context, select template, review chunk count |
| 2. After translation | All chunks translated, .tex assembled | Edit the assembled .tex, add missing content |
| 3. Compile failure | LaTeX compilation errors | Review errors, choose auto-fix/manual edit/abort |
| 4. Before final | PDF compiled successfully | Final visual review before output is delivered |

Modes: `auto` (no pauses), `co-pilot` (pause at all 4 points), `step-by-step` (pause after every chunk too)

Protocol: File-based IPC — writes `hitl_request.json`, waits for `hitl_response.json`. Works with CLI stdin, agentic tool use, or external UI.

## Key Design Decisions

- **LLMClient**: stdlib-only (urllib), no SDK dependency. Copied from ARC, stripped to ~250 lines.
- **Backward compat**: `compile_latex(content, dir) -> bool` and `translate_chunk(chunk, state)` signatures preserved. All 15 existing tests pass unchanged.
- **Config optional**: `doctotex convert input.docx` works with just `OPENAI_API_KEY` env var set. YAML config adds template/mode/model customization.
- **No streaming**: sync LLM calls only. XML tag parsing requires full response.

## CLI Usage (end state)

```bash
# Minimal — auto mode, generic template
doctotex convert paper.docx -o output/

# Co-pilot — pauses for user decisions
doctotex convert paper.docx -o output/ --template neurips --mode co-pilot

# With pre-supplied context (skips HITL point 1 prompt)
doctotex convert paper.docx --context "ML paper, Harvard citations" --template iclr

# Interactive setup
doctotex init

# Environment check
doctotex doctor
```

## Verification

1. `pytest tests/ -v` — all 15 existing + new tests pass
2. `doctotex doctor` — confirms pdflatex, API key, python-docx available
3. End-to-end: `doctotex convert test.docx -o test_output/ --mode auto` produces a PDF
4. HITL test: `doctotex convert test.docx --mode co-pilot` pauses at each intervention point
