from __future__ import annotations

import io
import json
import unittest
from unittest.mock import patch
from urllib.error import URLError

from studycrew.errors import ProviderError
from studycrew.providers import OllamaChatProvider


class ProviderTests(unittest.TestCase):
    def test_ollama_request_uses_non_streaming_chat_and_json_mode(self) -> None:
        body = json.dumps({"message": {"role": "assistant", "content": "{\"ok\": true}"}}).encode()
        with patch("studycrew.providers.urlopen", return_value=io.BytesIO(body)) as mocked:
            provider = OllamaChatProvider("http://localhost:11434/", "llama3.2", timeout=5)
            answer = provider.chat("system", "user", json_mode=True)
        request = mocked.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(answer, "{\"ok\": true}")
        self.assertEqual(request.full_url, "http://localhost:11434/api/chat")
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["format"], "json")
        self.assertEqual(payload["messages"][1]["content"], "user")

    def test_ollama_provider_wraps_unreachable_endpoint(self) -> None:
        with patch("studycrew.providers.urlopen", side_effect=URLError("offline")):
            with self.assertRaisesRegex(ProviderError, "Cannot reach Ollama"):
                OllamaChatProvider().chat("system", "user")

    def test_provider_rejects_bad_configuration_and_response_shape(self) -> None:
        with self.assertRaises(ValueError):
            OllamaChatProvider("localhost:11434")
        with self.assertRaises(ValueError):
            OllamaChatProvider(timeout=0)
        with patch("studycrew.providers.urlopen", return_value=io.BytesIO(b"{}")):
            with self.assertRaisesRegex(ProviderError, "message.content"):
                OllamaChatProvider().chat("system", "user")


if __name__ == "__main__":
    unittest.main()
