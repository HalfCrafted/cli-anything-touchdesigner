"""Preset: Wrap an existing operator in a feedback loop.

Takes a source operator path and creates a feedback -> composite -> level -> null
chain that feeds back from the null into the composite alongside the source.
"""


def generate(params):
    workspace = params.get("parent", "/project1/workspace")
    source = params["source"]
    prefix = params.get("prefix", "fb_loop")
    decay = params.get("decay", 0.95)
    blend_mode = params.get("blend_mode", "Add")

    return [
        # Feedback TOP
        {"method": "create_op", "params": {
            "op_type": "feedbackTOP", "name": f"{prefix}_fb", "parent": workspace}},

        # Composite to blend source + feedback
        {"method": "create_op", "params": {
            "op_type": "compositeTOP", "name": f"{prefix}_comp", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_comp", "name": "operand",
            "value": blend_mode}},

        # Level for decay
        {"method": "create_op", "params": {
            "op_type": "levelTOP", "name": f"{prefix}_level", "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_level", "name": "opacity",
            "value": decay}},

        # Output null
        {"method": "create_op", "params": {
            "op_type": "nullTOP", "name": f"{prefix}_out", "parent": workspace}},

        # Wiring
        {"method": "connect", "params": {
            "source": source,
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

        # Feedback reads from null output
        {"method": "set_param", "params": {
            "path": f"{workspace}/{prefix}_fb", "name": "top",
            "value": f"{workspace}/{prefix}_out"}},

        # Layout
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_fb", "x": 0, "y": 0}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_comp", "x": 300, "y": 0}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_level", "x": 600, "y": 0}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{prefix}_out", "x": 900, "y": 0}},
    ]
