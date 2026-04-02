# bridge_server.py — Paste this into a Text DAT named "callbacks1"
# Set it as the callbacks DAT for a Web Server DAT listening on port 9980.
#
# This handles WebSocket connections from the cli-anything-touchdesigner CLI
# and dispatches JSON-RPC 2.0 requests to the command_executor module.

import json
import traceback


def onWebSocketOpen(dat, client, uri):
    """Called when a CLI client connects via WebSocket."""
    _log(f"Client connected: {client}")
    response = {
        "jsonrpc": "2.0",
        "method": "connected",
        "params": {
            "touchdesigner_version": app.version,
            "project": project.name,
            "workspace": "/project1/workspace",
        },
    }
    dat.webSocketSendText(client, json.dumps(response))


def onWebSocketClose(dat, client):
    """Called when a CLI client disconnects."""
    _log(f"Client disconnected: {client}")


def onWebSocketReceiveText(dat, client, data):
    """Called for every incoming JSON-RPC request. Dispatches to executor."""
    try:
        request = json.loads(data)

        if request.get("jsonrpc") != "2.0" or "method" not in request:
            _send_error(dat, client, request.get("id"), -32600, "Invalid Request")
            return

        req_id = request.get("id")
        method = request["method"]
        params = request.get("params", {})

        # Dispatch to the command executor module
        result = op("command_executor").module.execute(method, params)

        response = {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": result,
        }
        dat.webSocketSendText(client, json.dumps(response))

    except Exception as e:
        _send_error(
            dat,
            client,
            request.get("id") if "request" in dir() else None,
            -32603,
            str(e),
            traceback.format_exc(),
        )


def onWebSocketReceiveBinary(dat, client, data):
    """Binary messages are not supported."""
    pass


def onWebSocketReceivePing(dat, client, data):
    dat.webSocketSendPong(client, data=data)


# HTTP handlers (not used but required by Web Server DAT)
def onHTTPRequest(webServerDAT, request, response):
    response["statusCode"] = 200
    response["statusReason"] = "OK"
    response["data"] = '{"status": "TouchDesigner Claude Bridge active"}'
    return response


def _send_error(dat, client, req_id, code, message, data=None):
    response = {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": code, "message": message},
    }
    if data:
        response["error"]["data"] = data
    dat.webSocketSendText(client, json.dumps(response))


def _log(msg):
    """Append to error_log Table DAT if it exists."""
    log_dat = op("error_log")
    if log_dat:
        log_dat.appendRow([absTime.seconds, msg])
    print(f"[claude_bridge] {msg}")
