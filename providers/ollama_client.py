import json
import urllib.request
import urllib.error
from typing import Generator, List, Dict, Any, Optional
from config import OLLAMA_BASE_URL, DEFAULT_MODEL, TEMPERATURE

class OllamaClient:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, default_model: str = DEFAULT_MODEL):
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model

    def is_available(self) -> bool:
        """Check if Ollama service is running."""
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags")
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                return resp.status == 200
        except Exception:
            return False

    def list_local_models(self) -> List[str]:
        """Return list of models downloaded in local Ollama."""
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags")
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    return [m.get("name") for m in data.get("models", [])]
        except Exception:
            pass
        return []

    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = TEMPERATURE,
    ) -> Generator[str, None, None]:
        """Stream chat tokens from Ollama using pure Python standard library."""
        target_model = model or self.default_model
        payload = json.dumps({
            "model": target_model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": temperature,
                "repeat_penalty": 1.15,
                "num_predict": 4096,
            }
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=180.0) as resp:
                for line in resp:
                    decoded_line = line.decode("utf-8").strip()
                    if not decoded_line:
                        continue
                    try:
                        chunk = json.loads(decoded_line)
                        msg = chunk.get("message", {})
                        content = msg.get("content", "")
                        if content:
                            yield content
                    except Exception:
                        continue
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = f": {e.read().decode('utf-8', errors='replace').strip()}"
            except Exception:
                pass
            yield f"[Ollama Error {e.code} ({e.reason}){detail}]"
        except urllib.error.URLError as e:
            yield f"[Ollama Connection Error: {e.reason}]"
        except Exception as e:
            yield f"[Ollama Error: {e}]"

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = TEMPERATURE,
    ) -> str:
        """Single non-streaming chat completion."""
        tokens = list(self.chat_stream(messages, model=model, temperature=temperature))
        return "".join(tokens)
