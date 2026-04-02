"""Preset: Evolving noise landscape with feedback loop.

Creates: noiseTOP -> compositeTOP -> levelTOP -> nullTOP, with feedbackTOP
looping back from the null output into the composite's second input.
"""


def generate(params):
    workspace = params.get("parent", "/project1/workspace")
    resolution = params.get("resolution", "1920x1080")
    w, h = resolution.split("x")
    prefix = params.get("prefix", "noise_land")
    noise_type = params.get("noise_type", "Simplex 3D")
    feedback = params.get("feedback", True)

    commands = [
        # Noise source
        {"method": "create_op", "params": {
            "op_type": "noiseTOP", "name": f"{prefix}_noise", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_noise", "name": "type", "value": noise_type}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_noise", "name": "resolutionw", "value": int(w)}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_noise", "name": "resolutionh", "value": int(h)}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_noise", "name": "period", "value": 2.0}},

        # Level for brightness/contrast
        {"method": "create_op", "params": {
            "op_type": "levelTOP", "name": f"{prefix}_level", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_level", "name": "opacity", "value": 0.95}},

        # Output null
        {"method": "create_op", "params": {
            "op_type": "nullTOP", "name": f"{prefix}_out", "parent": workspace}},
    ]

    if feedback:
        commands.extend([
            # Feedback TOP
            {"method": "create_op", "params": {
                "op_type": "feedbackTOP", "name": f"{prefix}_fb", "parent": workspace}},

            # Composite to blend noise + feedback
            {"method": "create_op", "params": {
                "op_type": "compositeTOP", "name": f"{prefix}_comp", "parent": workspace}},
            {"method": "set_param", "params": {
                "path": f"{workspace}/{prefix}_comp", "name": "operand", "value": "Add"}},

            # Wiring: noise -> comp[0], fb -> comp[1], comp -> level -> out
            {"method": "connect", "params": {
                "source": f"{workspace}/{prefix}_noise",
                "target": f"{workspace}/{prefix}_comp", "input_index": 0}},
            {"method": "connect", "params": {
                "source": f"{workspace}/{prefix}_fb",
                "target": f"{workspace}/{prefix}_comp", "input_index": 1}},
            {"method": "connect", "params": {
                "source": f"{workspace}/{prefix}_comp",
                "target": f"{workspace}/{prefix}_level"}},
            {"method": "connect", "params": {
                "source": f"{workspace}/{prefix}_level",
                "target": f"{workspace}/{prefix}_out"}},

            # Feedback target: read from null output
            {"method": "set_param", "params": {
                "path": f"{workspace}/{prefix}_fb", "name": "top",
                "value": f"{workspace}/{prefix}_out"}},

            # Layout
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_noise", "x": 0, "y": 0}},
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_fb", "x": 0, "y": -200}},
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_comp", "x": 300, "y": -100}},
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_level", "x": 600, "y": -100}},
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_out", "x": 900, "y": -100}},
        ])
    else:
        # Simple chain without feedback: noise -> level -> out
        commands.extend([
            {"method": "connect", "params": {
                "source": f"{workspace}/{prefix}_noise",
                "target": f"{workspace}/{prefix}_level"}},
            {"method": "connect", "params": {
                "source": f"{workspace}/{prefix}_level",
                "target": f"{workspace}/{prefix}_out"}},

            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_noise", "x": 0, "y": 0}},
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_level", "x": 300, "y": 0}},
            {"method": "set_position", "params": {
                "path": f"{workspace}/{prefix}_out", "x": 600, "y": 0}},
        ])

    return commands
