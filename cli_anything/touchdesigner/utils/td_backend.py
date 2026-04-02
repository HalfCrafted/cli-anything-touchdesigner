"""WebSocket client for communicating with TouchDesigner bridge."""

import asyncio
import json

import websockets

from .errors import TDConnectionError, TDTimeoutError
from .protocol import JsonRpcRequest, JsonRpcResponse

DEFAULT_HOST = "localhost"
DEFAULT_PORT = 9980
TIMEOUT = 10.0


class TDBackend:
    """Manages WebSocket connection to a running TouchDesigner instance."""

    def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT):
        self.host = host
        self.port = port
        self.uri = f"ws://{host}:{port}"
        self._ws = None
        self._loop = None

    async def connect(self):
        try:
            self._ws = await asyncio.wait_for(
                websockets.connect(self.uri),
                timeout=TIMEOUT,
            )
            # Read the welcome message sent by bridge on connect
            welcome_raw = await asyncio.wait_for(
                self._ws.recv(), timeout=TIMEOUT
            )
            return JsonRpcResponse(welcome_raw)
        except (ConnectionRefusedError, OSError) as e:
            raise TDConnectionError(
                f"Cannot connect to TouchDesigner at {self.uri}. "
                "Ensure TD is running with the claude_bridge Web Server DAT on port "
                f"{self.port}."
            ) from e
        except asyncio.TimeoutError as e:
            raise TDTimeoutError(TIMEOUT) from e

    def _is_open(self):
        if self._ws is None:
            return False
        # websockets v16+ uses .state, older versions use .closed
        if hasattr(self._ws, 'state'):
            from websockets.protocol import State
            return self._ws.state is State.OPEN
        return not getattr(self._ws, 'closed', True)

    async def send(self, method, params=None):
        if not self._is_open():
            await self.connect()
        request = JsonRpcRequest(method, params)
        await self._ws.send(request.to_json())
        try:
            raw = await asyncio.wait_for(self._ws.recv(), timeout=TIMEOUT)
        except asyncio.TimeoutError as e:
            raise TDTimeoutError(TIMEOUT) from e
        response = JsonRpcResponse(raw)
        response.raise_for_error()
        return response.result

    async def close(self):
        if self._ws is not None and self._is_open():
            await self._ws.close()

    def _get_loop(self):
        if self._loop is None or self._loop.is_closed():
            self._loop = asyncio.new_event_loop()
        return self._loop

    def send_sync(self, method, params=None):
        """Synchronous wrapper for use in Click commands."""
        loop = self._get_loop()
        try:
            return loop.run_until_complete(self.send(method, params))
        finally:
            # Clean up the websocket to avoid asyncio warnings on Windows
            loop.run_until_complete(self.close())

    def close_sync(self):
        loop = self._get_loop()
        loop.run_until_complete(self.close())


def get_backend(host=DEFAULT_HOST, port=DEFAULT_PORT):
    """Factory used by Click commands."""
    return TDBackend(host=host, port=port)
