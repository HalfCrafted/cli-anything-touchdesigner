---
name: "cli-anything-touchdesigner"
description: "Control TouchDesigner for generative/procedural art via CLI"
---

# cli-anything-touchdesigner

Control a running TouchDesigner instance to create generative and procedural art
visuals. Communicates over WebSocket using JSON-RPC 2.0.

## Prerequisites

- TouchDesigner 2024+ running with the claude_bridge Web Server DAT on port 9980
- Python 3.10+
- `pip install cli-anything-touchdesigner`

## Setup in TouchDesigner

1. Open TouchDesigner
2. Create a **Base COMP** named `claude_bridge`
3. Inside it, create a **Web Server DAT** (`webserver1`) on port **9980**
4. Create a **Text DAT** named `callbacks1` — paste contents of `td_project/bridge_server.py`
5. Set `callbacks1` as the Callbacks DAT on `webserver1`
6. Create a **Text DAT** named `command_executor` — paste contents of `td_project/command_executor.py`
7. Enable "Module on Demand" on `command_executor`
8. Create a **Table DAT** named `error_log` (optional, for debugging)
9. Create a **Base COMP** at `/project1/workspace` (the default workspace)

## Quick Start

```bash
# Check connection
cli-anything-touchdesigner project status --json

# Create a noise texture
cli-anything-touchdesigner op create noiseTOP --name my_noise --json

# Set parameters
cli-anything-touchdesigner param set /project1/workspace/my_noise period 3.0 --json

# Wire operators together
cli-anything-touchdesigner wire connect /project1/workspace/my_noise /project1/workspace/my_out --json

# Generate a complete noise landscape visual
cli-anything-touchdesigner gen noise-landscape --resolution 1920x1080 --json

# Create a custom GLSL shader
cli-anything-touchdesigner gen glsl-shader --name plasma --json

# Wrap an operator in a feedback loop
cli-anything-touchdesigner gen feedback-loop --source /project1/workspace/my_noise --json
```

## Command Groups

### `op` — Operator Management
- `op create <TYPE> [--name NAME] [--parent PATH]` — Create operator
- `op delete <PATH>` — Delete operator
- `op list [--parent PATH] [--family TOP|CHOP|SOP|COMP|MAT|DAT]` — List operators
- `op info <PATH>` — Detailed operator info with all parameters
- `op types` — List all available operator types

### `param` — Parameter Control
- `param set <PATH> <NAME> <VALUE>` — Set a parameter value
- `param get <PATH> <NAME>` — Get a parameter value
- `param pulse <PATH> <NAME>` — Pulse a parameter

### `wire` — Connections
- `wire connect <SOURCE> <TARGET> [--input-index N] [--output-index N]` — Connect operators
- `wire disconnect <PATH> [--input-index N]` — Disconnect an input
- `wire list [--parent PATH]` — List all connections

### `gen` — Generative Art Presets
- `gen noise-landscape [--resolution WxH] [--noise-type TYPE] [--feedback/--no-feedback]` — Evolving noise with feedback
- `gen glsl-shader [CODE] [--file PATH] [--name NAME]` — Custom GLSL shader
- `gen feedback-loop --source PATH [--decay FLOAT] [--blend-mode MODE]` — Feedback wrapper
- `gen particle-system [--count N] [--emitter sphere|box|grid|point]` — SOP particle instancing

### `project` — Project Management
- `project status` — Connection and project info
- `project save [PATH]` — Save project
- `project ping` — Check connectivity

### `exec` — Advanced
- `exec <CODE> [--eval]` — Execute arbitrary Python inside TouchDesigner

## Operator Types

**TOP:** noiseTOP, feedbackTOP, compositeTOP, glslTOP, constantTOP, levelTOP, transformTOP, blurTOP, edgeTOP, displaceTOP, renderTOP, outTOP, nullTOP, switchTOP, selectTOP, moviefileinTOP, rampTOP, cropTOP, resolutionTOP, flipTOP, hsvadjustTOP

**CHOP:** noiseCHOP, lfoCHOP, mathCHOP, filterCHOP, audiodevinCHOP, audiofileinCHOP, analyzeCHOP, nullCHOP, selectCHOP, constantCHOP

**SOP:** sphereSOP, boxSOP, gridSOP, noiseSOP, transformSOP, nullSOP, outSOP

**COMP:** geometryCOMP, baseCOMP, containerCOMP

**MAT:** phongMAT, pbrMAT, wireframeMAT, glslMAT

**DAT:** textDAT, tableDAT

## JSON Output

All commands support `--json` for structured output:

```json
{
  "path": "/project1/workspace/noise1",
  "name": "noise1",
  "type": "noiseTOP",
  "family": "TOP",
  "inputs": [],
  "outputs": [],
  "x": 0,
  "y": 0
}
```

## Workflow Pattern

1. Use `project status` to verify connection
2. Use `op create` to add operators to the workspace
3. Use `param set` to configure each operator
4. Use `wire connect` to build the signal chain
5. Use `op list` and `wire list` to inspect what you've built
6. Use `gen` commands for common patterns, then customize with atomic commands
