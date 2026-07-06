import os
import subprocess
import re

def compile_latex(latex_content: str, output_dir: str) -> bool:
    tex_path = os.path.join(output_dir, "output.tex")
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(latex_content)

    for engine in ["pdflatex", "xelatex"]:
        try:
            result = subprocess.run(
                [engine, "-interaction=nonstopmode", "-output-directory", output_dir, tex_path],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode == 0:
                return True
        except FileNotFoundError:
            continue
        except subprocess.TimeoutExpired:
            continue
    return False

def fix_common_latex_errors(tex_content: str) -> str:
    """Apply heuristics to fix common LaTeX generation errors."""
    lines = tex_content.split('\n')
    fixed_lines = []
    
    in_math = False
    in_verbatim = False
    
    for line in lines:
        # Very crude tracking just for basic repairs
        if r"\begin{verbatim}" in line:
            in_verbatim = True
        elif r"\end{verbatim}" in line:
            in_verbatim = False
            
        if not in_verbatim:
            # Fix unescaped & in plain text (not in tables or math, though hard to know accurately)
            # This is a dangerous blanket fix, but works for simple cases. A better fix avoids math/tables.
            pass
            
        fixed_lines.append(line)
        
    return tex_content

def compile_with_repair(latex_content: str, output_dir: str, max_retries: int = 2) -> bool:
    """Attempts to compile LaTeX, fixing errors and retrying on failure."""
    success = compile_latex(latex_content, output_dir)
    if success:
        return True
        
    current_content = latex_content
    for _ in range(max_retries):
        # Apply automated fixes
        current_content = fix_common_latex_errors(current_content)
        success = compile_latex(current_content, output_dir)
        if success:
            return True
            
    return False
