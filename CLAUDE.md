# CLI-Anything TouchDesigner Bridge

## What This Is

A CLI bridge that lets Claude (or any AI agent) control a running TouchDesigner instance over WebSocket. Claude issues shell commands, the bridge translates them into TD Python API calls, and visuals appear in real-time.

```
Claude ──shell──> cli-anything-touchdesigner ──WebSocket/JSON-RPC──> TouchDesigner
```

## Quick Start (< 5 minutes)

### 1. Install the CLI (once per machine)

```bash
cd <this-repo>
pip install -e .
```

### 2. Set up the bridge in TouchDesigner (once per project)

Open TouchDesigner, press **Alt+9** for textport, paste:

```python
exec(open(r'<path-to-repo>/td_project/bootstrap.py').read())
```

> **Important:** Edit `bootstrap.py` line file paths to match your local clone path first.

### 3. Start the timeline

Press the **Play** button in TD's timeline bar, or in textport:
```python
me.time.play = True
```

### 4. Test the connection

```bash
cli-anything-touchdesigner --json project ping
```

You should get `{"pong": true, ...}`.

## How Claude Should Use This

### MSYS/Git Bash Path Fix
Always set this before commands that contain `/project1/...` paths:
```bash
export MSYS_NO_PATHCONV=1
```

### Core Workflow
1. `cli-anything-touchdesigner --json project status` — verify connection
2. `cli-anything-touchdesigner --json op create <TYPE> --name <NAME>` — create operators
3. `cli-anything-touchdesigner --json param set <PATH> <PARAM> <VALUE>` — configure them
4. `cli-anything-touchdesigner --json wire connect <SRC> <DST>` — connect them
5. `cli-anything-touchdesigner --json op list` — inspect the workspace

### Making Things Animate
Noise TOPs are static unless driven by time. Use expressions:
```bash
cli-anything-touchdesigner --json exec "op('/project1/workspace/noise1').par.tz.expr = 'absTime.seconds * 0.3'"
```

### Key Parameter Names (discovered through trial)
- Noise TOP: `mono` (bool), `amp`, `offset`, `period`, `tx`/`ty`/`tz`, `type` (simplex3d, etc.)
- Composite TOP: `operand` (add, multiply, over, screen — **lowercase**)
- Level TOP: `opacity`, `brightness1`, `gamma1`
- HSV Adjust TOP: `hueoffset`, `saturationmult`
- Blur TOP: `size`
- Feedback TOP: `top` (path to source operator)

### Discovering Parameters
When unsure of a parameter name:
```bash
cli-anything-touchdesigner --json op info /project1/workspace/<name>
```

### Operator Types
Use `cli-anything-touchdesigner op types` to list all available types. Common ones:
- **TOP**: noiseTOP, feedbackTOP, compositeTOP, glslTOP, levelTOP, blurTOP, nullTOP, constantTOP, transformTOP, edgeTOP, displaceTOP, renderTOP, hsvadjustTOP
- **CHOP**: noiseCHOP, lfoCHOP, mathCHOP, constantCHOP
- **SOP**: sphereSOP, boxSOP, gridSOP, noiseSOP
- **COMP**: geometryCOMP, baseCOMP
- **MAT**: phongMAT, pbrMAT, glslMAT

### Arbitrary Python Execution
For anything the structured commands don't cover:
```bash
cli-anything-touchdesigner --json exec "op('/project1/workspace/foo').par.tz.expr = 'absTime.seconds'"
```

## Architecture

See [docs/architecture.md](docs/architecture.md) for full details.

## Gotchas

- **Timeline must be playing** for animation (`me.time.play = True`)
- **Non-commercial TD** limits resolution to 1280x1280 (warnings are harmless)
- **Operator type globals** are discovered dynamically — if a type doesn't exist in your TD build it's silently skipped
- **Composite TOP** requires 2+ inputs or it errors
- **Feedback TOP** needs a direct wire input AND the `top` parameter set
- **`--json` flag** goes BEFORE the subcommand: `cli-anything-touchdesigner --json op list`
- **Git Bash** mangles `/project1/...` paths — always `export MSYS_NO_PATHCONV=1`
- **WebSocket cleanup warnings** on Windows are cosmetic and harmless
