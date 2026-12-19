"""HTTP/1.0 requests for the Google-compatible gateway and llama-server."""

from livetranslate.config.defaults import LOCAL_HOST

import http.client
import json
import urllib.parse


class HTTP10Connection(http.client.HTTPConnection):
    _http_vsn = 10
    _http_vsn_str = "HTTP/1.0"


def _request(host, port, path, body, content_type, timeout):
    connection = HTTP10Connection(host, port, timeout=timeout)
    try:
        connection.request("POST", path, body=body, headers={
            "Content-Type": content_type, "Connection": "close",
        })
        with connection.getresponse() as response:
            raw = response.read()
            if response.status != 200:
                detail = raw.decode("utf-8", "replace")
                # Keep gateway errors concise without altering backend HTTP errors.
                if path == "/translate":
                    try:
                        error = json.loads(detail)
                        if isinstance(error, dict) and isinstance(error.get("error"), str):
                            detail = error["error"]
                    except ValueError:
                        pass
                raise RuntimeError(f"HTTP {response.status}: {detail[:1200]}")
            return json.loads(raw)
    finally:
        connection.close()


def flusher_url(port, source_lang, target_lang):
    """Build a YoutubeLiveChatFlusher URL with its literal substitution token."""
    return f"http://{LOCAL_HOST}:{port}/translate?q=$q&sl={source_lang}&tl={target_lang}"


def request_google(url, text, source_lang, target_lang, timeout):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "http" or not parts.hostname:
        raise ValueError("Local translation requires a local HTTP translation endpoint")
    # Use a form body rather than a query string to avoid URL-length limits.
    body = urllib.parse.urlencode({"q": text, "sl": source_lang, "tl": target_lang}).encode("ascii")
    return _request(parts.hostname, parts.port or 80, parts.path or "/translate",
                    body, "application/x-www-form-urlencoded", timeout)
