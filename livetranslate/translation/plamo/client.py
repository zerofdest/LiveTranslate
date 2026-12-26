"""HTTP/1.0 requests for the local translation gateway and llama-server."""

import http.client
import json
from urllib.parse import urlsplit

from livetranslate.translation.protocol import (
    CHAT_COMPLETIONS_PATH, EXTRA_TARGET_HEADER, LIVE_TRANSLATE_CLIENT,
    LIVE_TRANSLATE_HEADER, text_user_message,
)


class HTTP10Connection(http.client.HTTPConnection):
    _http_vsn = 10
    _http_vsn_str = "HTTP/1.0"


def _request(host, port, path, body, content_type, timeout, *, headers=None):
    connection = HTTP10Connection(host, port, timeout=timeout)
    try:
        connection.request("POST", path, body=body, headers={
            "Content-Type": content_type, "Connection": "close",
            **(headers or {}),
        })
        with connection.getresponse() as response:
            raw = response.read()
            if response.status != 200:
                detail = raw.decode("utf-8", "replace")
                # Keep gateway errors concise without altering backend HTTP errors.
                if path == CHAT_COMPLETIONS_PATH:
                    try:
                        message = json.loads(raw)["error"]["message"]
                        if isinstance(message, str):
                            detail = message
                    except (ValueError, TypeError, KeyError):
                        pass
                raise RuntimeError(f"HTTP {response.status}: {detail[:1200]}")
            return json.loads(raw)
    finally:
        connection.close()


def request_live_translation(url, text, timeout, *, extra_slot=None):
    parts = urlsplit(url)
    if parts.scheme != "http" or not parts.hostname:
        raise ValueError("Local translation requires a local HTTP translation endpoint")
    body = json.dumps({"messages": [text_user_message(text)]}, ensure_ascii=False).encode("utf-8")
    headers = {LIVE_TRANSLATE_HEADER: LIVE_TRANSLATE_CLIENT}
    if extra_slot is not None:
        headers[EXTRA_TARGET_HEADER] = extra_slot
    return _request(parts.hostname, parts.port or 80, parts.path or CHAT_COMPLETIONS_PATH,
                    body, "application/json", timeout, headers=headers)
