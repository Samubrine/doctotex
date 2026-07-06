import json
import os
import time
from typing import Dict, Any

def write_request(output_dir: str, point_id: str, context: Dict[str, Any]) -> str:
    """Writes a HITL request to disk and returns the path."""
    os.makedirs(output_dir, exist_ok=True)
    request_path = os.path.join(output_dir, "hitl_request.json")
    
    payload = {
        "point_id": point_id,
        "context": context,
        "status": "pending"
    }
    
    with open(request_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        
    return request_path

def read_response(output_dir: str) -> Dict[str, Any] | None:
    """Reads a HITL response if it exists, otherwise returns None."""
    response_path = os.path.join(output_dir, "hitl_response.json")
    
    if not os.path.exists(response_path):
        return None
        
    try:
        with open(response_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return None

def wait_for_response(output_dir: str, timeout_seconds: int = 3600, poll_interval: float = 1.0) -> Dict[str, Any]:
    """Blocks until a response is received or timeout is reached."""
    start_time = time.time()
    
    # Remove any stale response file
    response_path = os.path.join(output_dir, "hitl_response.json")
    if os.path.exists(response_path):
        try:
            os.remove(response_path)
        except OSError:
            pass
            
    while time.time() - start_time < timeout_seconds:
        response = read_response(output_dir)
        if response is not None:
            # Clean up both files after successful read
            try:
                os.remove(response_path)
                request_path = os.path.join(output_dir, "hitl_request.json")
                if os.path.exists(request_path):
                    os.remove(request_path)
            except OSError:
                pass
            return response
            
        time.sleep(poll_interval)
        
    raise TimeoutError(f"No HITL response received within {timeout_seconds} seconds")
