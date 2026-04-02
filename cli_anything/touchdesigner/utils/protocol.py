"""JSON-RPC 2.0 protocol helpers for TouchDesigner bridge."""

import json
import uuid

from .errors import TDCommandError


class JsonRpcRequest:
    """A JSON-RPC 2.0 request message."""

    def __init__(self, method, params=None):
        self.id = str(uuid.uuid4())[:8]
        self.method = method
        self.params = params or {}

    def to_json(self):
        return json.dumps({
            "jsonrpc": "2.0",
            "id": self.id,
            "method": self.method,
            "params": self.params,
        })


class JsonRpcResponse:
    """A parsed JSON-RPC 2.0 response message."""

    def __init__(self, raw):
        data = json.loads(raw) if isinstance(raw, str) else raw
        self.id = data.get("id")
        self.result = data.get("result")
        self.error = data.get("error")
        self.method = data.get("method")  # for notifications

    @property
    def success(self):
        return self.error is None

    def raise_for_error(self):
        if self.error:
            raise TDCommandError(
                self.error.get("code", -1),
                self.error.get("message", "Unknown error"),
                self.error.get("data"),
            )
