import pytest
import json
import urllib.error
from unittest.mock import patch, MagicMock
from doctotex.llm.client import LLMClient, LLMClientError

@pytest.fixture
def client():
    return LLMClient(api_key="test-key")

def test_client_init_requires_api_key():
    with pytest.raises(ValueError, match="api_key must be provided"):
        LLMClient(api_key="")

def test_client_complete_success(client):
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response_data = {
        "choices": [
            {
                "message": {
                    "content": "Test response"
                }
            }
        ]
    }
    mock_response.read.return_value = json.dumps(mock_response_data).encode("utf-8")
    mock_response.__enter__.return_value = mock_response

    with patch("urllib.request.urlopen", return_value=mock_response) as mock_urlopen:
        result = client.complete(messages=[{"role": "user", "content": "Hello"}], model="test-model")
        assert result == "Test response"
        mock_urlopen.assert_called_once()
        req = mock_urlopen.call_args[0][0]
        assert req.get_header("Authorization") == "Bearer test-key"
        assert req.get_header("Content-type") == "application/json"
        
        request_data = json.loads(req.data.decode("utf-8"))
        assert request_data["model"] == "test-model"
        assert request_data["messages"] == [{"role": "user", "content": "Hello"}]

@patch("time.sleep", return_value=None)
def test_client_complete_retry_on_429(mock_sleep, client):
    # First response is 429, second is 200
    mock_429 = urllib.error.HTTPError(url="url", code=429, msg="Too Many Requests", hdrs={}, fp=None)
    
    mock_200 = MagicMock()
    mock_200.status = 200
    mock_200.read.return_value = json.dumps({"choices": [{"message": {"content": "Retry success"}}]}).encode("utf-8")
    mock_200.__enter__.return_value = mock_200

    with patch("urllib.request.urlopen", side_effect=[mock_429, mock_200]) as mock_urlopen:
        result = client.complete(messages=[], model="test-model")
        assert result == "Retry success"
        assert mock_urlopen.call_count == 2
        mock_sleep.assert_called_once_with(2) # base_delay * 2**0 = 2

@patch("time.sleep", return_value=None)
def test_client_complete_no_retry_on_400(mock_sleep, client):
    mock_400_fp = MagicMock()
    mock_400_fp.read.return_value = b'{"error": "Bad Request"}'
    mock_400 = urllib.error.HTTPError(url="url", code=400, msg="Bad Request", hdrs={}, fp=mock_400_fp)
    
    with patch("urllib.request.urlopen", side_effect=mock_400) as mock_urlopen:
        with pytest.raises(LLMClientError, match="HTTP 400: .*Bad Request"):
            client.complete(messages=[], model="test-model")
        
        assert mock_urlopen.call_count == 1
        mock_sleep.assert_not_called()

@patch("time.sleep", return_value=None)
def test_client_complete_max_retries(mock_sleep, client):
    mock_500 = urllib.error.HTTPError(url="url", code=500, msg="Internal Server Error", hdrs={}, fp=None)
    
    with patch("urllib.request.urlopen", side_effect=mock_500) as mock_urlopen:
        with pytest.raises(LLMClientError, match="Max retries reached"):
            client.complete(messages=[], model="test-model")
        
        # Initial attempt + 4 retries = 5 attempts
        assert mock_urlopen.call_count == 5
        assert mock_sleep.call_count == 4
