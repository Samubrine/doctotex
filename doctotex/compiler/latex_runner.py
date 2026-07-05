import os
import subprocess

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
