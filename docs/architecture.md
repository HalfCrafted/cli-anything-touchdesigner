# Architecture

## Overview

```
┌──────────────────────┐     WebSocket (JSON-RPC 2.0)     ┌──────────────────────┐
│  External CLI        │ ──────────────────────────────>   │  TouchDesigner       │
│                      │     ws://localhost:9980            │                      │
│  cli-anything-       │ <──────────────────────────────   │  Web Server DAT      │
│  touchdesigner       │     JSON responses                │  ├─ callbacks1       │
│                      │                                   │  ├─ command_executor │
│  Python 3.10+        │                                   │  └─ /workspace/      │
│  Click CLI framework │                                   │      (operators)     │
└──────────────────────┘                                   └──────────────────────┘
```

## Protocol: JSON-RPC 2.0

Every request:
```json
{"jsonrpc": "2.0", "id": "abc123", "method": "create_op", "params": {"op_type": "noiseTOP", "name": "noise1"}}
```

Every response:
```json
{"jsonrpc": "2.0", "id": "abc123", "result": {"path": "/project1/workspace/noise1", "type": "noiseTOP"}}
```

Errors:
```json
{"jsonrpc": "2.0", "id": "abc123", "error": {"code": -32603, "message": "Operator not found"}}
```

## File Layout

```
├── setup.py                        # Package definition, entry point
├── requirements.txt                # click, websockets, prompt_toolkit
├── CLAUDE.md                       # Agent instructions
│
├── td_project/                     # Files that live INSIDE TouchDesigner
│   ├── bootstrap.py                # One-liner setup script for TD textport
│   ├── bridge_server.py            # Web Server DAT callbacks
│   ├── command_executor.py         # JSON-RPC method dispatch
│   └── presets/                    # Generative art command sequences
│       ├── noise_landscape.py
│       ├── glsl_shader.py
│       ├── feedback_loop.py
│       └── particle_system.py
│
├── cli_anything/touchdesigner/     # External CLI package
│   ├── cli.py                      # Main Click group
│   ├── commands/
│   │   ├── operator.py             # op create/delete/list/info
│   │   ├── parameter.py            # param set/get/pulse
│   │   ├── connect.py              # wire connect/disconnect/list
│   │   ├── project.py              # project status/save/ping
│   │   └── generative.py           # gen noise-landscape/glsl-shader/etc.
│   ├── utils/
│   │   ├── td_backend.py           # WebSocket client
│   │   ├── protocol.py             # JSON-RPC message classes
│   │   ├── op_types.py             # Operator type constants
│   │   └── errors.py               # Error classes
│   └── skills/
│       └── SKILL.md                # CLI-Anything agent discovery doc
│
└── docs/
    ├── architecture.md             # This file
    └── td-setup.md                 # Detailed TouchDesigner setup guide
```

## Available JSON-RPC Methods

| Method | Description |
|--------|-------------|
| `ping` | Health check |
| `status` | TD version, FPS, workspace op count |
| `create_op` | Create operator by type and name |
| `delete_op` | Delete operator by path |
| `list_ops` | List operators in a container |
| `get_op` | Get operator details + all parameters |
| `set_param` | Set a parameter value |
| `get_param` | Get a parameter value |
| `pulse_param` | Pulse a parameter |
| `connect` | Wire two operators together |
| `disconnect` | Disconnect an operator input |
| `list_connections` | List all connections in a container |
| `set_position` | Set node position in network editor |
| `execute_python` | Run arbitrary Python in TD |
| `save_project` | Save the TD project |
| `list_op_types` | List available operator types |

## TouchDesigner Side

The bridge runs inside TD as two Text DATs:

- **`bridge_server.py`** — Web Server DAT callbacks. Receives WebSocket messages, parses JSON-RPC, dispatches to executor, sends responses.
- **`command_executor.py`** — Maps method names to TD Python API calls (`op().create()`, `par.`, `inputConnectors`, etc.). Operator types are discovered dynamically at first use.

## CLI Side

Built with Click. Each command group (`op`, `param`, `wire`, `project`, `gen`) maps to a JSON-RPC method via the `TDBackend` WebSocket client. The `--json` flag switches output to structured JSON for agent consumption.
