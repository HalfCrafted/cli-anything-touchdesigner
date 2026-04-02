"""Preset: Custom GLSL shader TOP.

Creates a GLSL TOP with user-provided or default fragment shader code,
plus a null output.
"""

DEFAULT_SHADER = """\
// Default generative shader: animated plasma
uniform float uTime;

out vec4 fragColor;

void main() {
    vec2 uv = vUV.st;
    float t = uTime * 0.5;

    float r = sin(uv.x * 10.0 + t) * 0.5 + 0.5;
    float g = sin(uv.y * 10.0 + t * 1.3) * 0.5 + 0.5;
    float b = sin((uv.x + uv.y) * 8.0 + t * 0.7) * 0.5 + 0.5;

    fragColor = vec4(r, g, b, 1.0);
}
"""


def generate(params):
    workspace = params.get("parent", "/project1/workspace")
    name = params.get("name", "glsl_custom")
    resolution = params.get("resolution", "1920x1080")
    w, h = resolution.split("x")
    shader_code = params.get("shader_code") or DEFAULT_SHADER

    return [
        # Create GLSL TOP
        {"method": "create_op", "params": {
            "op_type": "glslTOP", "name": name, "parent": workspace}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{name}", "name": "resolutionw", "value": int(w)}},
        {"method": "set_param", "params": {
            "path": f"{workspace}/{name}", "name": "resolutionh", "value": int(h)}},

        # Set the pixel shader code via execute_python (GLSL DAT is internal)
        {"method": "execute_python", "params": {
            "code": (
                f"glsl = op('{workspace}/{name}')\n"
                f"glsl.par.pixeldat.val = glsl.name + '_pixel'\n"
                f"pixel_dat = op('{workspace}').create(textDAT, '{name}_pixel')\n"
                f"pixel_dat.text = '''{shader_code}'''"
            ),
        }},

        # Output null
        {"method": "create_op", "params": {
            "op_type": "nullTOP", "name": f"{name}_out", "parent": workspace}},
        {"method": "connect", "params": {
            "source": f"{workspace}/{name}",
            "target": f"{workspace}/{name}_out"}},

        # Layout
        {"method": "set_position", "params": {
            "path": f"{workspace}/{name}", "x": 0, "y": 0}},
        {"method": "set_position", "params": {
            "path": f"{workspace}/{name}_out", "x": 300, "y": 0}},
    ]
