from doctotex.hitl.session import HITLSession
from unittest.mock import patch

def test_should_pause():
    # auto mode
    session = HITLSession("auto", "output/")
    assert not session.should_pause("pre_translate")
    assert not session.should_pause("compile_error")
    
    # co-pilot mode
    session = HITLSession("co-pilot", "output/")
    assert session.should_pause("pre_translate")
    assert session.should_pause("post_translate")
    assert session.should_pause("compile_error")
    assert session.should_pause("pre_finalize")
    assert not session.should_pause("after_chunk_1")
    
    # step-by-step mode
    session = HITLSession("step-by-step", "output/")
    assert session.should_pause("pre_translate")
    assert session.should_pause("after_chunk_1")

@patch("doctotex.hitl.session.write_request")
@patch("doctotex.hitl.session.wait_for_response")
def test_pause_skips_in_auto(mock_wait, mock_write):
    session = HITLSession("auto", "output/")
    result = session.pause("pre_translate", {"key": "value"})
    assert result == {"action": "continue", "updates": {}}
    mock_write.assert_not_called()
    mock_wait.assert_not_called()

@patch("doctotex.hitl.session.write_request")
@patch("doctotex.hitl.session.wait_for_response")
def test_pause_blocks_in_copilot(mock_wait, mock_write):
    mock_wait.return_value = {"action": "continue", "updates": {"template": "iclr"}}
    
    session = HITLSession("co-pilot", "output/")
    result = session.pause("pre_translate", {"files": 3})
    
    assert result["action"] == "continue"
    assert result["updates"]["template"] == "iclr"
    mock_write.assert_called_once_with("output/", "pre_translate", {"files": 3})
    mock_wait.assert_called_once_with("output/")
