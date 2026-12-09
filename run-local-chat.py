import json
import re
import sys
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen


class DuckDuckGoResults(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.results = []
        self.current = None
        self.capture = None
        self.capture_tag = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if "result__a" in classes:
            self.current = {"url": attrs.get("href", ""), "title": "", "snippet": ""}
            self.results.append(self.current)
            self.capture, self.capture_tag, self.text = "title", tag, []
        elif "result__snippet" in classes and self.current is not None:
            self.capture, self.capture_tag, self.text = "snippet", tag, []

    def handle_data(self, data):
        if self.capture:
            self.text.append(data)

    def handle_endtag(self, tag):
        if self.capture and tag == self.capture_tag:
            self.current[self.capture] = " ".join(" ".join(self.text).split())
            self.capture = self.capture_tag = None
            self.text = []


class IsolatedHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        route = urlparse(self.path).path
        if route == "/browser-search":
            return self._browser_search()
        if route != "/youtube-search":
            return self._json_response(404, {"error": "This SAMI server does not have the requested search route. Restart it from the updated package folder."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 12_000:
                return self._json_response(400, {"error": "Invalid search request."})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                return self._json_response(400, {"error": "Expected a JSON object."})
            term = str(payload.get("query", "")).strip()[:100]
            api_key = str(payload.get("key", "")).strip()[:256]
            if not term or not api_key:
                return self._json_response(400, {"error": "Enter a search and a YouTube Data API key."})

            params = urlencode({
                "part": "snippet", "type": "video", "videoEmbeddable": "true",
                "maxResults": 12, "q": term, "key": api_key,
            })
            request = Request(
                f"https://youtube.googleapis.com/youtube/v3/search?{params}",
                headers={"User-Agent": "SAMI-Local-Chat/1.0"},
            )
            with urlopen(request, timeout=15) as response:
                data = json.loads(response.read(1_000_000).decode("utf-8"))
            results = []
            for item in data.get("items", []):
                video_id = item.get("id", {}).get("videoId", "")
                snippet = item.get("snippet", {})
                if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                    results.append({
                        "videoId": video_id,
                        "title": snippet.get("title", "YouTube video"),
                        "channel": snippet.get("channelTitle", ""),
                        "description": str(snippet.get("description", ""))[:360],
                        "publishedAt": snippet.get("publishedAt", ""),
                    })
            return self._json_response(200, {"results": results})
        except HTTPError as error:
            if error.code == 403:
                return self._json_response(403, {"error": "YouTube rejected the API key or the search quota is used up. Check the key and YouTube Data API v3 settings."})
            return self._json_response(502, {"error": "YouTube search failed. Check the API key and try again."})
        except (URLError, TimeoutError, ValueError, OSError):
            return self._json_response(502, {"error": "YouTube search is unavailable. Check your internet connection and API key."})

    def _browser_search(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 4_000:
                return self._json_response(400, {"error": "Invalid web search request."})
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(payload, dict):
                return self._json_response(400, {"error": "Expected a JSON object."})
            term = str(payload.get("query", "")).strip()[:200]
            if not term:
                return self._json_response(400, {"error": "Enter a search phrase."})
            params = urlencode({"q": term, "kl": "us-en"})
            request = Request(
                f"https://html.duckduckgo.com/html/?{params}",
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36", "Accept": "text/html"},
            )
            with urlopen(request, timeout=15) as response:
                html = response.read(2_000_000).decode("utf-8", errors="replace")
            parser = DuckDuckGoResults()
            parser.feed(html)
            results = []
            for item in parser.results:
                raw_url = item.get("url", "")
                parsed = urlparse(raw_url if not raw_url.startswith("//") else "https:" + raw_url)
                if parsed.hostname and (parsed.hostname == "duckduckgo.com" or parsed.hostname.endswith(".duckduckgo.com")) and parsed.path == "/l/":
                    raw_url = parse_qs(parsed.query).get("uddg", [""])[0]
                target = urlparse(raw_url)
                if target.scheme not in ("http", "https") or not target.netloc:
                    continue
                title = item.get("title", "").strip()
                if not title:
                    continue
                results.append({"title": title[:240], "url": raw_url[:2000], "snippet": item.get("snippet", "")[:500]})
                if len(results) >= 12:
                    break
            return self._json_response(200, {"query": term, "results": results})
        except HTTPError:
            return self._json_response(502, {"error": "The search provider declined the request. Wait a moment and try again."})
        except (URLError, TimeoutError, ValueError, OSError):
            return self._json_response(502, {"error": "Web search could not connect. Check your internet connection and try again."})

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        video_id = query.get("id", [""])[0]
        if parsed.path in ("/youtube-info", "/youtube-thumb"):
            if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                return self._json_response(400, {"error": "Invalid YouTube video ID."})
            if parsed.path == "/youtube-info":
                return self._youtube_info(video_id)
            return self._youtube_thumbnail(video_id)
        return super().do_GET()

    def _youtube_info(self, video_id):
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        endpoint = "https://www.youtube.com/oembed?" + urlencode({"url": video_url, "format": "json"})
        request = Request(endpoint, headers={"User-Agent": "SAMI-Local-Chat/1.0"})
        try:
            with urlopen(request, timeout=10) as response:
                info = json.loads(response.read(256_000).decode("utf-8"))
            return self._json_response(200, {
                "title": info.get("title", "YouTube video"),
                "author": info.get("author_name", ""),
            })
        except (URLError, TimeoutError, ValueError, OSError):
            return self._json_response(502, {"error": "Video details could not be loaded."})

    def _youtube_thumbnail(self, video_id):
        request = Request(
            f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
            headers={"User-Agent": "SAMI-Local-Chat/1.0"},
        )
        try:
            with urlopen(request, timeout=10) as response:
                image = response.read(2_000_000)
                content_type = response.headers.get_content_type()
            if not content_type.startswith("image/"):
                return self._json_response(502, {"error": "YouTube did not return a thumbnail."})
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(image)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(image)
        except (URLError, TimeoutError, OSError):
            return self._json_response(502, {"error": "Video artwork could not be loaded."})

    def _json_response(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        # These headers let supported browsers enable SharedArrayBuffer and
        # ONNX Runtime WebAssembly threads for local multi-core inference.
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "credentialless")
        super().end_headers()


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8010
    server = ThreadingHTTPServer(("127.0.0.1", port), lambda *args, **kwargs: IsolatedHandler(*args, directory=str(folder), **kwargs))
    print(f"Local chatbot: http://localhost:{port}/local-chat.html", flush=True)
    print("Keep this window open while using the chatbot. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nChatbot server stopped.")
    finally:
        server.server_close()
