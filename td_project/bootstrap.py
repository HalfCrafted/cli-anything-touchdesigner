# BOOTSTRAP SCRIPT — Paste this entire script into TouchDesigner's Textport (Alt+9)
# It creates the full claude_bridge infrastructure automatically.

import os

# === 1. Create workspace ===
if op('/project1/workspace') is None:
    op('/project1').create(baseCOMP, 'workspace')
    print('[bootstrap] Created /project1/workspace')
else:
    print('[bootstrap] /project1/workspace already exists')

# === 2. Create bridge container ===
if op('/project1/claude_bridge') is None:
    op('/project1').create(baseCOMP, 'claude_bridge')
    print('[bootstrap] Created /project1/claude_bridge')
else:
    print('[bootstrap] /project1/claude_bridge already exists')

bridge = op('/project1/claude_bridge')

# === 3. Create error_log Table DAT ===
if op('/project1/claude_bridge/error_log') is None:
    log = bridge.create(tableDAT, 'error_log')
    log.appendRow(['time', 'message'])
    print('[bootstrap] Created error_log')

# === 4. Create command_executor Text DAT ===
executor_code = open(r'C:\Users\adama\Desktop\touchdesigner\td_project\command_executor.py', 'r').read()
if op('/project1/claude_bridge/command_executor') is None:
    ex = bridge.create(textDAT, 'command_executor')
else:
    ex = op('/project1/claude_bridge/command_executor')
ex.text = executor_code
ex.par.extension = 'py'
# Test module compilation
try:
    m = ex.module
    print(f'[bootstrap] command_executor module OK: {m}')
except Exception as e:
    print(f'[bootstrap] WARNING: command_executor module error: {e}')
    print('[bootstrap] Will retry after full bootstrap completes.')
print('[bootstrap] Created/updated command_executor')

# === 5. Create callbacks Text DAT ===
callbacks_code = open(r'C:\Users\adama\Desktop\touchdesigner\td_project\bridge_server.py', 'r').read()
if op('/project1/claude_bridge/callbacks1') is None:
    cb = bridge.create(textDAT, 'callbacks1')
else:
    cb = op('/project1/claude_bridge/callbacks1')
cb.text = callbacks_code
cb.par.extension = 'py'
print('[bootstrap] Created/updated callbacks1')

# === 6. Create Web Server DAT ===
if op('/project1/claude_bridge/webserver1') is None:
    ws = bridge.create(webserverDAT, 'webserver1')
else:
    ws = op('/project1/claude_bridge/webserver1')
ws.par.port = 9980
ws.par.callbacks = op('/project1/claude_bridge/callbacks1')
print('[bootstrap] Created/updated webserver1 on port 9980')

ws.par.active = True
print(f'[bootstrap] WebServer active: {ws.par.active.eval()}')

print('')
print('=== Claude Bridge Ready! ===')
print('WebSocket server on ws://localhost:9980')
print('Workspace at /project1/workspace')
print('')
print('Test with: cli-anything-touchdesigner project ping')
