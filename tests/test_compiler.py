import os
from doctotex.compiler.latex_runner import compile_latex, compile_with_repair

def test_compile_latex_mocked(tmp_path, monkeypatch):
    import subprocess
    def mock_run(*args, **kwargs):
        class MockResult:
            returncode = 0
        return MockResult()
        
    monkeypatch.setattr(subprocess, "run", mock_run)
    assert compile_latex("test", str(tmp_path))

def test_compile_with_repair_success(tmp_path, monkeypatch):
    import subprocess
    def mock_run(*args, **kwargs):
        class MockResult:
            returncode = 0
        return MockResult()
        
    monkeypatch.setattr(subprocess, "run", mock_run)
    assert compile_with_repair("test", str(tmp_path))

def test_compile_with_repair_failure(tmp_path, monkeypatch):
    import subprocess
    def mock_run(*args, **kwargs):
        class MockResult:
            returncode = 1
        return MockResult()
        
    monkeypatch.setattr(subprocess, "run", mock_run)
    assert not compile_with_repair("test", str(tmp_path))
