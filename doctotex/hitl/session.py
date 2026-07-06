import os
from typing import Dict, Any, Literal
from doctotex.hitl.checkpoint import write_request, wait_for_response

HitlMode = Literal["auto", "co-pilot", "step-by-step"]

class HITLSession:
    def __init__(self, mode: HitlMode, output_dir: str):
        self.mode = mode
        self.output_dir = output_dir

    def should_pause(self, point_id: str) -> bool:
        if self.mode == "auto":
            return False
        if self.mode == "co-pilot":
            return point_id in ["pre_translate", "post_translate", "compile_error", "pre_finalize"]
        if self.mode == "step-by-step":
            return True
        return False

    def pause(self, point_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Pauses execution and waits for human input if mode dictates it."""
        if not self.should_pause(point_id):
            return {"action": "continue", "updates": {}}
            
        write_request(self.output_dir, point_id, context)
        # Block until response is written by human/UI
        response = wait_for_response(self.output_dir)
        return response
