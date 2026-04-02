# command_executor.py — Paste this into a Text DAT named "command_executor"
# Enable "Module on Demand" in the DAT's parameters.
#
# This module dispatches JSON-RPC method calls to TouchDesigner Python API operations.

WORKSPACE = "/project1/workspace"

# Dynamically build OP_TYPE_MAP from available TD globals.
# This avoids NameError on operator types that don't exist in this TD build.
_DESIRED_TYPES = [
    # TOPs
    "noiseTOP", "feedbackTOP", "compositeTOP", "glslTOP", "constantTOP",
    "levelTOP", "transformTOP", "blurTOP", "edgeTOP", "displaceTOP",
    "renderTOP", "outTOP", "nullTOP", "switchTOP", "selectTOP",
    "moviefileinTOP", "rampTOP", "cropTOP", "resolutionTOP", "flipTOP",
    "hsvadjustTOP",
    # CHOPs
    "noiseCHOP", "lfoCHOP", "mathCHOP", "filterCHOP", "audiodevinCHOP",
    "audiofileinCHOP", "analyzeCHOP", "nullCHOP", "selectCHOP",
    "constantCHOP", "audiodevoutCHOP",
    # SOPs
    "sphereSOP", "boxSOP", "gridSOP", "noiseSOP", "transformSOP",
    "nullSOP", "outSOP",
    # COMPs
    "geometryCOMP", "baseCOMP", "containerCOMP",
    # MATs
    "phongMAT", "pbrMAT", "wireframeMAT", "glslMAT",
    # DATs
    "textDAT", "tableDAT",
]

def _build_op_type_map():
    """Build the map at call time so TD globals are available."""
    import td as _td
    result = {}
    for name in _DESIRED_TYPES:
        # TD injects operator type constants into the td module and builtins
        val = getattr(_td, name, None)
        if val is None:
            try:
                val = eval(name)
            except:
                pass
        if val is not None:
            result[name] = val
    return result

# Lazy init — built on first use
OP_TYPE_MAP = None

def _get_op_type_map():
    global OP_TYPE_MAP
    if OP_TYPE_MAP is None:
        OP_TYPE_MAP = _build_op_type_map()
    return OP_TYPE_MAP

# ── Dispatch ──────────────────────────────────────────────────────────────────


def execute(method, params):
    """Main dispatch. Returns a dict that becomes the JSON-RPC result."""
    dispatch = {
        "ping": cmd_ping,
        "status": cmd_status,
        "create_op": cmd_create_op,
        "delete_op": cmd_delete_op,
        "list_ops": cmd_list_ops,
        "get_op": cmd_get_op,
        "set_param": cmd_set_param,
        "get_param": cmd_get_param,
        "pulse_param": cmd_pulse_param,
        "connect": cmd_connect,
        "disconnect": cmd_disconnect,
        "list_connections": cmd_list_connections,
        "set_position": cmd_set_position,
        "execute_python": cmd_execute_python,
        "save_project": cmd_save_project,
        "list_op_types": cmd_list_op_types,
    }
    handler = dispatch.get(method)
    if not handler:
        raise ValueError(f"Unknown method: {method}. Available: {list(dispatch.keys())}")
    return handler(params)


# ── Operator Commands ─────────────────────────────────────────────────────────


def cmd_create_op(params):
    op_type = params["op_type"]
    name = params.get("name")
    parent_path = params.get("parent", WORKSPACE)

    type_map = _get_op_type_map()
    if op_type not in type_map:
        raise ValueError(
            f"Unknown op type: {op_type}. Valid types: {sorted(type_map.keys())}"
        )

    parent = op(parent_path)
    if parent is None:
        raise ValueError(f"Parent not found: {parent_path}")

    td_type = type_map[op_type]
    new_op = parent.create(td_type, name) if name else parent.create(td_type)

    # Track in registry if it exists
    registry = op("op_registry")
    if registry:
        registry.appendRow([new_op.path, new_op.opType, absTime.seconds])

    return _op_info(new_op)


def cmd_delete_op(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")
    path = target.path
    target.destroy()
    return {"deleted": path}


def cmd_list_ops(params):
    parent_path = params.get("parent", WORKSPACE)
    family_filter = params.get("family")
    parent = op(parent_path)
    if parent is None:
        raise ValueError(f"Parent not found: {parent_path}")

    ops_list = []
    for child in parent.children:
        if family_filter and child.family != family_filter:
            continue
        ops_list.append(_op_info(child))
    return {"operators": ops_list, "count": len(ops_list)}


def cmd_get_op(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")
    info = _op_info(target)
    info["parameters"] = {}
    for p in target.pars("*"):
        try:
            info["parameters"][p.name] = {
                "value": p.eval(),
                "default": p.default,
                "min": getattr(p, "min", None),
                "max": getattr(p, "max", None),
                "mode": str(p.mode),
            }
        except:
            info["parameters"][p.name] = {"value": str(p), "error": True}
    return info


# ── Parameter Commands ────────────────────────────────────────────────────────


def cmd_set_param(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")

    param_name = params["name"]
    value = params["value"]

    p = getattr(target.par, param_name, None)
    if p is None:
        raise ValueError(f"Parameter not found: {param_name} on {params['path']}")

    setattr(target.par, param_name, value)
    return {
        "path": target.path,
        "param": param_name,
        "value": getattr(target.par, param_name).eval(),
    }


def cmd_get_param(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")
    param_name = params["name"]
    p = getattr(target.par, param_name, None)
    if p is None:
        raise ValueError(f"Parameter not found: {param_name}")
    return {"path": target.path, "param": param_name, "value": p.eval()}


def cmd_pulse_param(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")
    getattr(target.par, params["name"]).pulse()
    return {"pulsed": params["name"], "path": target.path}


# ── Connection Commands ───────────────────────────────────────────────────────


def cmd_connect(params):
    src = op(params["source"])
    dst = op(params["target"])
    if src is None:
        raise ValueError(f"Source not found: {params['source']}")
    if dst is None:
        raise ValueError(f"Target not found: {params['target']}")

    src_idx = params.get("output_index", 0)
    dst_idx = params.get("input_index", 0)

    src.outputConnectors[src_idx].connect(dst.inputConnectors[dst_idx])
    return {"connected": f"{src.path}[{src_idx}] -> {dst.path}[{dst_idx}]"}


def cmd_disconnect(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")
    input_index = params.get("input_index", 0)
    target.inputConnectors[input_index].disconnect()
    return {"disconnected": f"{target.path}[{input_index}]"}


def cmd_list_connections(params):
    parent_path = params.get("parent", WORKSPACE)
    parent = op(parent_path)
    if parent is None:
        raise ValueError(f"Parent not found: {parent_path}")
    connections = []
    for child in parent.children:
        for i, inp in enumerate(child.inputs):
            if inp is not None:
                connections.append({
                    "source": inp.path,
                    "target": child.path,
                    "input_index": i,
                })
    return {"connections": connections}


# ── Layout Commands ───────────────────────────────────────────────────────────


def cmd_set_position(params):
    target = op(params["path"])
    if target is None:
        raise ValueError(f"Operator not found: {params['path']}")
    if "x" in params:
        target.nodeX = params["x"]
    if "y" in params:
        target.nodeY = params["y"]
    return {"path": target.path, "x": target.nodeX, "y": target.nodeY}


# ── Project Commands ──────────────────────────────────────────────────────────


def cmd_save_project(params):
    path = params.get("path")
    if path:
        project.save(path)
    else:
        project.save()
    return {"saved": project.name, "path": str(project.folder)}


def cmd_status(params):
    ws = op(WORKSPACE)
    return {
        "version": app.version,
        "project": project.name,
        "fps": me.time.rate,
        "frame": absTime.frame,
        "workspace_ops": len(ws.children) if ws else 0,
    }


def cmd_ping(params):
    return {"pong": True, "time": absTime.seconds}


def cmd_list_op_types(params):
    return {"op_types": sorted(_get_op_type_map().keys())}


# ── Advanced ──────────────────────────────────────────────────────────────────


def cmd_execute_python(params):
    """Execute arbitrary Python inside TD. Advanced use only."""
    code = params["code"]
    if params.get("eval", False):
        result = eval(code)
    else:
        exec(code)
        result = None
    return {"executed": True, "result": str(result) if result is not None else None}


# ── Helpers ───────────────────────────────────────────────────────────────────


def _op_info(o):
    """Standard operator info dict."""
    return {
        "path": o.path,
        "name": o.name,
        "type": o.opType,
        "family": o.family,
        "inputs": [inp.path for inp in o.inputs if inp],
        "outputs": [out.path for out in o.outputs if out],
        "x": o.nodeX,
        "y": o.nodeY,
    }
