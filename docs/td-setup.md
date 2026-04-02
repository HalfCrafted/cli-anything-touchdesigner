# TouchDesigner Setup Guide

## Prerequisites

- TouchDesigner 2024+ (free non-commercial or licensed)
- Python 3.10+ on your system (for the CLI side)

## Automated Setup (Recommended)

1. Open TouchDesigner with a new or existing project
2. Press **Alt+9** to open the textport
3. Edit `td_project/bootstrap.py` — update the file paths on the `open()` lines to match where you cloned this repo
4. Paste in the textport:
   ```python
   exec(open(r'C:\path\to\repo\td_project\bootstrap.py').read())
   ```
5. Start the timeline: click Play or type `me.time.play = True`

The bootstrap creates:
- `/project1/workspace` — Base COMP where operators are created
- `/project1/claude_bridge/webserver1` — Web Server DAT on port 9980
- `/project1/claude_bridge/callbacks1` — WebSocket callback handlers
- `/project1/claude_bridge/command_executor` — Command dispatch module
- `/project1/claude_bridge/error_log` — Debug logging table

## Manual Setup

If the bootstrap doesn't work for your setup:

1. Create a **Base COMP** at `/project1/workspace`
2. Create a **Base COMP** at `/project1/claude_bridge`
3. Inside `claude_bridge`:
   - Create a **Text DAT** named `command_executor`
     - Paste contents of `td_project/command_executor.py`
     - Set file extension to `.py`
   - Create a **Text DAT** named `callbacks1`
     - Paste contents of `td_project/bridge_server.py`
     - Set file extension to `.py`
   - Create a **Web Server DAT** named `webserver1`
     - Set Port to **9980**
     - Set Callbacks DAT to `callbacks1`
     - Set Active to **ON**
   - Create a **Table DAT** named `error_log` (optional, for debugging)

## Verifying the Setup

From your terminal:
```bash
pip install -e /path/to/repo
cli-anything-touchdesigner --json project ping
```

Expected: `{"pong": true, "time": ...}`

## Troubleshooting

### "Cannot connect to TouchDesigner"
- Is TD running?
- Is the webserver1 DAT **active**? Check `webserver1 > Active = ON`
- Is the port 9980? Check `webserver1 > Port = 9980`
- Windows Firewall blocking localhost? Rare but possible.

### "Not enough sources specified"
- Composite TOP needs 2+ inputs wired
- Feedback TOP needs a direct wire input

### "Unknown op type: ... Valid types: []"
- The command_executor module hasn't been loaded yet. Access it once: in textport run `print(op('/project1/claude_bridge/command_executor').module)`

### Static/no animation
- **Is the timeline playing?** Press Play or `me.time.play = True`
- Noise TOPs need time-driven expressions on `tz`: `op('noise1').par.tz.expr = 'absTime.seconds * 0.3'`

### Resolution warnings
- Non-commercial TD limits textures to 1280x1280. These warnings are harmless.

## Saving Your Work

The bridge setup lives in the TD project file (.toe). Save your project (`Ctrl+S`) after running bootstrap to preserve it. Next time you open the .toe file, just activate the webserver: `op('/project1/claude_bridge/webserver1').par.active = True`
