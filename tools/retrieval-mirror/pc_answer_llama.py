"""Local llama.cpp transport for the checked-answer PC evaluator."""
import http.client
import json
from pathlib import Path


MODEL_FILENAME = "gemma-4-E2B-it-Q4_0.gguf"
CONTEXT_TOKENS = 2048


class LlamaRequestError(RuntimeError):
    """A response from the local model server could not be used."""


class LlamaServer:
    def __init__(self, port, timeout=180):
        if not 1 <= port <= 65535 or timeout <= 0:
            raise ValueError("port must be 1–65535 and timeout must be positive")
        self.port = port
        self.timeout = timeout
        self.model_id = MODEL_FILENAME

    def request(self, path, payload=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        method = "GET" if payload is None else "POST"
        body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        try:
            connection.request(method, path, body=body, headers={"Content-Type": "application/json"})
            response = connection.getresponse()
            data = response.read()
            if response.status != 200:
                raise LlamaRequestError(f"{path} returned HTTP {response.status}")
            result = json.loads(data)
        except (OSError, http.client.HTTPException, ValueError) as error:
            raise LlamaRequestError(f"{path} failed: {error}") from error
        finally:
            connection.close()
        if not isinstance(result, dict):
            raise LlamaRequestError(f"{path} did not return a JSON object")
        return result

    def verify(self):
        """Require the dedicated E2B model and device-sized context before sending cases."""
        props = self.request("/props")
        model_path = str(props.get("model_path", "")).replace("\\", "/")
        filename = Path(model_path).name
        if filename != MODEL_FILENAME:
            raise LlamaRequestError(f"Expected {MODEL_FILENAME}, server reported {filename or 'no model path'}")
        settings = props.get("default_generation_settings")
        n_ctx = settings.get("n_ctx") if isinstance(settings, dict) else None
        if n_ctx != CONTEXT_TOKENS:
            raise LlamaRequestError(f"Expected {CONTEXT_TOKENS}-token context, server reported {n_ctx}")
        listing = self.request("/v1/models").get("data", [])
        if (not isinstance(listing, list) or len(listing) != 1
                or not isinstance(listing[0], dict) or not isinstance(listing[0].get("id"), str)):
            raise LlamaRequestError("Expected exactly one loaded model ID")
        self.model_id = listing[0]["id"]
        return {"model_file": filename, "model_path": model_path, "model_id": self.model_id, "context_tokens": n_ctx}

    def generate(self, system, user, max_tokens):
        return self._generate(system, user, max_tokens, schema=None)

    def generate_json(self, system, user, schema, max_tokens):
        return self._generate(system, user, max_tokens, schema=schema)

    def _generate(self, system, user, max_tokens, schema):
        structured = schema is not None
        request = {
            "model": self.model_id,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.0 if structured else 0.2,
            "top_k": 1 if structured else 20,
            "top_p": 1.0 if structured else 0.9,
            "min_p": 0.0,
            "typical_p": 1.0,
            "repeat_penalty": 1.0,
            "samplers": ["top_k", "top_p", "temperature"],
            "max_tokens": max_tokens,
            "cache_prompt": False,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        if structured:
            request["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "checked_answer", "strict": True, "schema": json.loads(schema)},
            }
        response = self.request("/v1/chat/completions", request)
        try:
            message = response["choices"][0]["message"]
            visible = message["content"]
        except (IndexError, KeyError, TypeError) as error:
            raise LlamaRequestError("The model response has no visible message") from error
        if visible is None and not message.get("reasoning_content"):
            return ""
        if not isinstance(visible, str) or (not visible and message.get("reasoning_content")):
            raise LlamaRequestError("The model returned no visible text. Check its Gemma chat and reasoning settings.")
        return visible
