import json
import time
import urllib.request
import urllib.error
from typing import Any, Dict, List

class LLMClientError(Exception):
    pass

class LLMClient:
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1"):
        if not api_key:
            raise ValueError("api_key must be provided")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def complete(self, messages: List[Dict[str, str]], model: str, max_tokens: int = 4096, temperature: float = 0.0) -> str:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        data = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers, method="POST")
        
        max_retries = 4
        base_delay = 2
        
        for attempt in range(max_retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=120) as response:
                    if response.status == 200:
                        response_data = json.loads(response.read().decode("utf-8"))
                        return response_data["choices"][0]["message"]["content"]
                    else:
                        raise LLMClientError(f"Unexpected status code: {response.status}")
            except urllib.error.HTTPError as e:
                if e.code in [429, 500, 502, 503, 504]:
                    if attempt == max_retries:
                        raise LLMClientError(f"Max retries reached. Last HTTP error: {e.code} {e.reason}")
                else:
                    # Client errors (400, 401, 403, etc.) should not be retried
                    try:
                        error_body = e.read().decode("utf-8")
                    except Exception:
                        error_body = str(e)
                    raise LLMClientError(f"HTTP {e.code}: {error_body}")
            except urllib.error.URLError as e:
                if attempt == max_retries:
                    raise LLMClientError(f"Max retries reached. Last URL error: {e.reason}")
            except Exception as e:
                raise LLMClientError(f"Unexpected error: {str(e)}")
                
            # Wait before retrying (exponential backoff)
            time.sleep(base_delay * (2 ** attempt))
            
        raise LLMClientError("Max retries reached.")
