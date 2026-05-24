import json, time, re
from typing import Any, Callable, Dict, List, Optional, Tuple


class NeoResponse:
    def __init__(self, body: Any = None, status: int = 200, headers: Dict = None):
        self.body = body
        self.status = status
        self.headers = headers or {"Content-Type": "application/json"}

    def json(self, data: Any, status: int = 200) -> 'NeoResponse':
        self.body = data; self.status = status; return self

    def text(self, data: str, status: int = 200) -> 'NeoResponse':
        self.headers["Content-Type"] = "text/plain"; self.body = data; self.status = status; return self

    def redirect(self, url: str, status: int = 302) -> 'NeoResponse':
        self.headers["Location"] = url; self.status = status; return self

    def render(self) -> Dict:
        return {"status": self.status, "headers": self.headers, "body": json.dumps(self.body) if not isinstance(self.body, str) else self.body}


class NeoWeb:
    """Standalone web backend library - independent of NeonServer and NeonBridge."""

    def __init__(self, prefix: str = "", debug: bool = False):
        self.prefix = prefix
        self.debug = debug
        self._routes: List[Dict] = []
        self._global_middleware: List[Callable] = []
        self._not_found_handler: Optional[Callable] = None
        self._error_handler: Optional[Callable] = None
        self._request_log: List[Dict] = []

    def _add_route(self, method: str, path: str, handler: Callable, middleware: List[Callable] = None):
        full_path = self.prefix + path
        regex = re.compile("^" + re.sub(r":(\w+)", r"(?P<\1>[^/]+)", full_path) + "$")
        self._routes.append({"method": method.upper(), "path": full_path, "regex": regex, "handler": handler, "middleware": middleware or []})

    def get(self, path: str, *middleware): 
        def d(f): self._add_route("GET", path, f, list(middleware)); return f
        return d

    def post(self, path: str, *middleware):
        def d(f): self._add_route("POST", path, f, list(middleware)); return f
        return d

    def put(self, path: str, *middleware):
        def d(f): self._add_route("PUT", path, f, list(middleware)); return f
        return d

    def delete(self, path: str, *middleware):
        def d(f): self._add_route("DELETE", path, f, list(middleware)); return f
        return d

    def patch(self, path: str, *middleware):
        def d(f): self._add_route("PATCH", path, f, list(middleware)); return f
        return d

    def use(self, *middleware: Callable) -> 'NeoWeb':
        self._global_middleware.extend(middleware)
        return self

    def not_found(self, handler: Callable) -> Callable:
        self._not_found_handler = handler
        return handler

    def error(self, handler: Callable) -> Callable:
        self._error_handler = handler
        return handler

    def dispatch(self, method: str, path: str, body: Any = None, headers: Dict = None) -> Dict:
        ctx = {"method": method.upper(), "path": path, "body": body, "headers": headers or {}, "params": {}, "query": {}}
        if "?" in path:
            ctx["path"], qs = path.split("?", 1)
            ctx["query"] = dict(p.split("=", 1) for p in qs.split("&") if "=" in p)

        for mw in self._global_middleware:
            stop = mw(ctx)
            if isinstance(stop, NeoResponse):
                return stop.render()

        for route in self._routes:
            if route["method"] == ctx["method"]:
                m = route["regex"].match(ctx["path"])
                if m:
                    ctx["params"] = m.groupdict()
                    resp = NeoResponse()
                    self._request_log.append({"ts": time.time(), "method": method, "path": path})
                    try:
                        for mw in route["middleware"]:
                            stop = mw(ctx, resp)
                            if isinstance(stop, NeoResponse):
                                return stop.render()
                        result = route["handler"](ctx, resp)
                        if isinstance(result, NeoResponse):
                            return result.render()
                        if result is not None:
                            resp.body = result
                        return resp.render()
                    except Exception as e:
                        if self._error_handler:
                            return self._error_handler(e, ctx, resp).render()
                        return NeoResponse({"error": str(e)}, 500).render()

        if self._not_found_handler:
            return self._not_found_handler(ctx, NeoResponse()).render()
        return NeoResponse({"error": "Not Found", "path": path}, 404).render()

    def group(self, prefix: str) -> 'NeoWeb':
        return NeoWeb(prefix=self.prefix + prefix, debug=self.debug)

    def routes(self) -> List[Dict]:
        return [{"method": r["method"], "path": r["path"]} for r in self._routes]

    def logs(self, limit: int = 20) -> List[Dict]:
        return self._request_log[-limit:]
