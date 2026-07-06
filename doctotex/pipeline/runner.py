import os
from doctotex.config import DoctotexConfig
from doctotex.parser.chunker import chunk_document
from doctotex.core.state import TranslationState
from doctotex.llm.translator import translate_chunk
from doctotex.templates.registry import get_template
from doctotex.bib.writer import write_bib_file
from doctotex.compiler.latex_runner import compile_with_repair
from doctotex.hitl.session import HITLSession

def run_pipeline(docx_path: str, output_dir: str, config: DoctotexConfig) -> bool:
    os.makedirs(output_dir, exist_ok=True)
    session = HITLSession(config.mode, output_dir)
    state = TranslationState(document_context=config.context)
    
    # 1. Parse
    chunks = chunk_document(docx_path)
    
    # HITL: pre_translate
    pre_resp = session.pause("pre_translate", {
        "chunk_count": len(chunks),
        "template": config.template
    })
    if pre_resp.get("action") == "abort":
        return False
    if "template" in pre_resp.get("updates", {}):
        config.template = pre_resp["updates"]["template"]
    if "context" in pre_resp.get("updates", {}):
        state.document_context = pre_resp["updates"]["context"]
        
    template_def = get_template(config.template)
    
    # 2. Translate
    latex_parts = []
    for i, chunk in enumerate(chunks):
        state.chunk_index = i
        latex_part = translate_chunk(chunk, state)
        latex_parts.append(latex_part)
        
        # HITL: step-by-step chunk review
        chunk_resp = session.pause(f"after_chunk_{i}", {
            "chunk_index": i,
            "latex": latex_part
        })
        if chunk_resp.get("action") == "abort":
            return False
            
    body_tex = "\n".join(latex_parts)
    
    # HITL: post_translate
    post_resp = session.pause("post_translate", {
        "body_tex": body_tex
    })
    if post_resp.get("action") == "abort":
        return False
    if "body_tex" in post_resp.get("updates", {}):
        body_tex = post_resp["updates"]["body_tex"]
        
    # Assemble full tex
    bib_path = os.path.join(output_dir, "references.bib")
    write_bib_file(state.citations, bib_path)
    
    footer = "\\end{document}\n"
    # Basic inclusion of bib file if needed (depends on template)
    full_latex = f"{template_def.preamble}\begin{{document}}\n{body_tex}\n{footer}"
    
    # 3. Compile
    while True:
        success = compile_with_repair(full_latex, output_dir)
        if success:
            break
            
        # HITL: compile_error
        err_resp = session.pause("compile_error", {
            "message": "Compilation failed."
        })
        if err_resp.get("action") == "abort":
            return False
        if "full_latex" in err_resp.get("updates", {}):
            full_latex = err_resp["updates"]["full_latex"]
            continue
        break # Exit loop if not aborted but no latex update provided
        
    # 4. Finalize
    if success:
        fin_resp = session.pause("pre_finalize", {
            "success": True
        })
        if fin_resp.get("action") == "abort":
            return False
            
    return success
