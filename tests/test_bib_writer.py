import os
from doctotex.bib.writer import write_bib_file

def test_write_bib_file(tmp_path):
    citations = {
        "Smith2020": "Smith, J. (2020). Example paper.",
        "Jones2021": "Jones, A. {Special} chars."
    }
    
    out_file = tmp_path / "references.bib"
    success = write_bib_file(citations, str(out_file))
    
    assert success is True
    assert out_file.exists()
    
    content = out_file.read_text(encoding="utf-8")
    assert "@misc{Smith2020," in content
    assert "note = {Smith, J. (2020). Example paper.}" in content
    assert "@misc{Jones2021," in content
    assert "note = {Jones, A. \{Special\} chars.}" in content
