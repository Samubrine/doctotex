from typing import Dict

def write_bib_file(citations: Dict[str, str], output_path: str) -> bool:
    """
    Write a dictionary of citations to a .bib file.
    Creates basic @misc entries with the full reference in the 'note' field.
    """
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            for key, ref in citations.items():
                safe_ref = ref.replace('{', '\{').replace('}', '\}')
                f.write(f"@misc{{{key},\n")
                f.write(f"  note = {{{safe_ref}}}\n")
                f.write("}\n\n")
        return True
    except IOError:
        return False
