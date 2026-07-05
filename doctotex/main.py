import os
from doctotex.core.state import TranslationState
from doctotex.parser.chunker import chunk_document
from doctotex.llm.translator import translate_chunk  # noqa: F401
from doctotex.compiler.latex_runner import compile_latex

def convert_document(docx_path: str, output_dir: str) -> None:
    os.makedirs(output_dir, exist_ok=True)

    chunks = chunk_document(docx_path)
    state = TranslationState()

    final_latex = "\\documentclass{article}\\begin{document}\n"

    for chunk in chunks:
        # Note: translate_chunk stub needs a real LLM wrapper here in prod
        # latex_part = translate_chunk(chunk, state, real_llm_client)
        # Using chunk as placeholder for skeleton integration
        final_latex += chunk + "\n"

    final_latex += "\\end{document}"

    success = compile_latex(final_latex, output_dir)
    if not success:
        raise RuntimeError(
            f"compile_latex failed for output directory '{output_dir}'. "
            "Check that pdflatex is installed or configure a fallback tool."
        )
