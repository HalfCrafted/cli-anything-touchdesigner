"""Preset: SOP-based particle system with instancing and rendering.

Creates a geometry COMP with instanced particles, a camera, light,
and render TOP for output.
"""


def generate(params):
    workspace = params.get("parent", "/project1/workspace")
    prefix = params.get("prefix", "particles")
    count = params.get("count", 10000)
    emitter = params.get("emitter", "sphere")

    emitter_map = {
        "sphere": "sphereSOP",
        "box": "boxSOP",
        "grid": "gridSOP",
        "point": "sphereSOP",  # sphere with radius 0
    }
    emitter_type = emitter_map.get(emitter, "sphereSOP")

    commands = [
        # Geometry COMP for the particle system
        {"method": "create_op", "params": {
            "op_type": "geometryCOMP", "name": f"{prefix}_geo", "parent": workspace}},

        # Inside the geo: emitter SOP for particle positions
        {"method": "create_op", "params": {
            "op_type": emitter_type, "name": "emitter",
            "parent": f"{workspace}/{prefix}_geo"}},

        # Noise SOP to scatter the emitter points
        {"method": "create_op", "params": {
            "op_type": "noiseSOP", "name": "scatter",
            "parent": f"{workspace}/{prefix}_geo"}},
        {"method": "connect", "params": {
            "source": f"{workspace}/{prefix}_geo/emitter",
            "target": f"{workspace}/{prefix}_geo/scatter"}},

        # Output SOP
        {"method": "create_op", "params": {
            "op_type": "outSOP", "name": "out1",
            "parent": f"{workspace}/{prefix}_geo"}},
        {"method": "connect", "params": {
            "source": f"{workspace}/{prefix}_geo/scatter",
            "target": f"{workspace}/{prefix}_geo/out1"}},

        # Enable instancing on the geo COMP
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_geo", "name": "instancing", "value": 1}},

        # Noise CHOP for animated instance transforms
        {"method": "create_op", "params": {
            "op_type": "noiseCHOP", "name": f"{prefix}_motion", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_motion", "name": "length",
            "value": count}},

        # Material
        {"method": "create_op", "params": {
            "op_type": "phongMAT", "name": f"{prefix}_mat", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_mat", "name": "diff",
            "value": "0.2 0.6 1.0"}},

        # Camera
        {"method": "create_op", "params": {
            "op_type": "geometryCOMP", "name": f"{prefix}_cam", "parent": workspace}},

        # Render TOP
        {"method": "create_op", "params": {
            "op_type": "renderTOP", "name": f"{prefix}_render", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_render", "name": "resolutionw",
            "value": 1920}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_render", "name": "resolutionh",
            "value": 1080}},

        # Null output
        {"method": "create_op", "params": {
            "op_type": "nullTOP", "name": f"{prefix}_out", "parent": workspace}},
        {"method": "connect", "params": {
            "source": f"{workspace}/{prefix}_render",
            "target": f"{workspace}/{prefix}_out"}},

        # Layout
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_geo", "x": 0, "y": 0}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_motion", "x": 0, "y": -200}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_mat", "x": 0, "y": -400}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_render", "x": 400, "y": 0}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_out", "x": 700, "y": 0}},
    ]

    # If point emitter, scale emitter down to zero
    if emitter == "point":
        commands.append({"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_geo/emitter",
            "name": "radius", "value": 0}})

    return commands
