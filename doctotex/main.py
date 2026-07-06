import os
from doctotex.config import DoctotexConfig
from doctotex.pipeline.runner import run_pipeline

def convert_document(docx_path: str, output_dir: str) -> None:
    config = DoctotexConfig(mode="auto", template="article")
    success = run_pipeline(docx_path, output_dir, config)
    
    if not success:
        raise RuntimeError(
            f"compile_latex failed for output directory '{output_dir}'. "
            "Check that pdflatex is installed or configure a fallback tool."
        )
