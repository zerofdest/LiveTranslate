"""HTTP/1.0 requests for the local translation gateway and llama-server."""

import http.client
import json
from urllib.parse import urlsplit

from livetranslate.translation.protocol import (
    CHAT_COMPLETIONS_PATH, EXTRA_TARGET_HEADER, LIVE_TRANSLATE_CLIENT,
    LIVE_TRANSLATE_HEADER, SOURCE_LANGUAGE_HEADER, text_user_message,
)


# Only the managed client opts into a two-record response on an actual
# PLaMo retry. An ordinary OpenAI-compatible request always gets plain JSON.
RETRY_HEADER = "X-LiveTranslate-Retry-Progress"
RETRY_FORMAT = "application/x-ndjson"


class HTTP10Connection(http.client.HTTPConnection):
    _http_vsn = 10
    _http_vsn_str = "HTTP/1.0"


def _raise_http_error(status, payload, detail=""):
    if not detail and isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, dict) and isinstance(error.get("message"), str):
            detail = error["message"]
    exc = RuntimeError(f"HTTP {status}: {(detail or str(payload))[:1200]}")
    if isinstance(payload, dict) and isinstance(payload.get("usage"), dict):
        exc.usage = payload["usage"]
    raise exc


def _read_retry(response):
    # The gateway flushed the first line when the first attempt came back
    # empty. The next socket read now gets the full original timeout, once.
    event = json.loads(response.readline())
    if not isinstance(event, dict) or event.get("event") != "retry":
        raise ValueError("Invalid PLaMo retry notification")
    try:
        final = json.loads(response.readline())
        if final["status"] != 200:
            _raise_http_error(final["status"], final["body"])
        return final["body"]
    except Exception as exc:
        # If the second attempt times out we still know the first one's cost.
        # A completed gateway error already includes the cumulative counts.
        if not getattr(exc, "usage", None) and isinstance(event.get("usage"), dict):
            exc.usage = event["usage"]
        raise


def _request(host, port, path, body, content_type, timeout, *, headers=None):
    connection = HTTP10Connection(host, port, timeout=timeout)
    try:
        connection.request("POST", path, body=body, headers={
            "Content-Type": content_type, "Connection": "close",
            **(headers or {}),
        })
        with connection.getresponse() as response:
            if (response.status == 200 and headers and RETRY_HEADER in headers
                    and response.headers.get_content_type() == RETRY_FORMAT):
                return _read_retry(response)
            raw = response.read()
            if response.status != 200:
                detail = raw.decode("utf-8", "replace")
                try:
                    payload = json.loads(raw)
                except ValueError:
                    payload = None
                # Keep gateway errors concise without altering backend HTTP errors.
                if path == CHAT_COMPLETIONS_PATH and isinstance(payload, dict):
                    detail = ""
                _raise_http_error(response.status, payload, detail)
            return json.loads(raw)
    finally:
        connection.close()


def request_live_translation(url, text, timeout, *, extra_slot=None, source_language=None):
    parts = urlsplit(url)
    if parts.scheme != "http" or not parts.hostname:
        raise ValueError("Local translation requires a local HTTP translation endpoint")
    body = json.dumps({"messages": [text_user_message(text)]}, ensure_ascii=False).encode("utf-8")
    headers = {LIVE_TRANSLATE_HEADER: LIVE_TRANSLATE_CLIENT, RETRY_HEADER: RETRY_FORMAT}
    if source_language is not None:
        headers[SOURCE_LANGUAGE_HEADER] = source_language
    if extra_slot is not None:
        headers[EXTRA_TARGET_HEADER] = extra_slot
    return _request(parts.hostname, parts.port or 80, parts.path or CHAT_COMPLETIONS_PATH,
                    body, "application/json", timeout, headers=headers)
