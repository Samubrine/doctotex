import os
import subprocess
from unittest.mock import patch, MagicMock
from doctotex.compiler.latex_runner import compile_latex


def test_compile_latex_writes_tex_file(tmp_path):
    """compile_latex always writes the .tex source file regardless of pdflatex availability."""
    valid_latex = r"\documentclass{article}\begin{document}Hello\end{document}"
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        compile_latex(valid_latex, str(tmp_path))
    assert (tmp_path / "output.tex").exists()
    assert (tmp_path / "output.tex").read_text() == valid_latex


def test_compile_latex_returns_true_on_success(tmp_path):
    """compile_latex returns True when pdflatex exits with return code 0."""
    valid_latex = r"\documentclass{article}\begin{document}Hello\end{document}"
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        result = compile_latex(valid_latex, str(tmp_path))
    assert result is True


def test_compile_latex_returns_false_on_nonzero_exit(tmp_path):
    """compile_latex returns False when pdflatex exits with a non-zero return code."""
    invalid_latex = r"\begin{document}No documentclass\end{document}"
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=1)
        result = compile_latex(invalid_latex, str(tmp_path))
    assert result is False


def test_compile_latex_returns_false_when_pdflatex_missing(tmp_path):
    """compile_latex returns False gracefully when pdflatex is not installed."""
    valid_latex = r"\documentclass{article}\begin{document}Hello\end{document}"
    with patch("subprocess.run", side_effect=FileNotFoundError):
        result = compile_latex(valid_latex, str(tmp_path))
    assert result is False


def test_compile_latex_invokes_pdflatex_with_correct_args(tmp_path):
    """compile_latex calls pdflatex with nonstopmode and the correct output directory."""
    valid_latex = r"\documentclass{article}\begin{document}Hello\end{document}"
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        compile_latex(valid_latex, str(tmp_path))
    call_args = mock_run.call_args
    cmd = call_args[0][0]
    assert cmd[0] == "pdflatex"
    assert "-interaction=nonstopmode" in cmd
    assert "-output-directory" in cmd
    assert str(tmp_path) in cmd


def test_compile_latex_real_pdflatex_or_graceful_skip(tmp_path):
    """Integration: runs real pdflatex if available, else verifies graceful False return."""
    valid_latex = r"\documentclass{article}\begin{document}Hello\end{document}"
    try:
        subprocess.run(["pdflatex", "--version"], capture_output=True, check=True)
        pdflatex_available = True
    except (FileNotFoundError, subprocess.CalledProcessError):
        pdflatex_available = False

    result = compile_latex(valid_latex, str(tmp_path))

    if pdflatex_available:
        assert result is True
        assert (tmp_path / "output.pdf").exists()
    else:
        assert result is False
