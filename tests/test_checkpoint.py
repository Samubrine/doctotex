import json
import os
import threading
import time
import pytest
from doctotex.hitl.checkpoint import write_request, read_response, wait_for_response

def test_write_read_request(tmp_path):
    output_dir = str(tmp_path)
    
    # Write request
    req_path = write_request(output_dir, "pre_translate", {"files": 5})
    assert os.path.exists(req_path)
    
    with open(req_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    assert data["point_id"] == "pre_translate"
    assert data["context"]["files"] == 5

def test_wait_for_response(tmp_path):
    output_dir = str(tmp_path)
    
    # Write a request
    write_request(output_dir, "test_point", {})
    
    def simulate_user_response():
        time.sleep(0.2)
        resp_path = os.path.join(output_dir, "hitl_response.json")
        with open(resp_path, "w", encoding="utf-8") as f:
            json.dump({"action": "continue"}, f)
            
    thread = threading.Thread(target=simulate_user_response)
    thread.start()
    
    # This should block until the thread writes the file
    response = wait_for_response(output_dir, timeout_seconds=2, poll_interval=0.1)
    
    assert response["action"] == "continue"
    assert not os.path.exists(os.path.join(output_dir, "hitl_request.json"))
    assert not os.path.exists(os.path.join(output_dir, "hitl_response.json"))

def test_wait_for_response_timeout(tmp_path):
    output_dir = str(tmp_path)
    with pytest.raises(TimeoutError):
        wait_for_response(output_dir, timeout_seconds=0.1, poll_interval=0.05)
