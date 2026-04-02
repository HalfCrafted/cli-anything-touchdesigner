"""Generative art commands: noise-landscape, glsl-shader, feedback-loop, particle-system."""

import json
import sys
import os

import click

# Add td_project to path so we can import presets
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "td_project"))


@click.group("gen")
def gen_group():
    """Generate common visual patterns and effects."""
    pass


@gen_group.command("noise-landscape")
@click.option("--resolution", "-r", default="1920x1080", help="Output resolution WxH")
@click.option("--noise-type", type=click.Choice(
    ["Perlin", "Simplex 2D", "Simplex 3D", "Sparse"]),
    default="Simplex 3D", help="Noise algorithm")
@click.option("--feedback/--no-feedback", default=True,
              help="Include feedback loop for evolving patterns")
@click.option("--prefix", default="noise_land", help="Name prefix for created operators")
@click.option("--parent", "-p", default="/project1/workspace")
@click.pass_context
def noise_landscape(ctx, resolution, noise_type, feedback, prefix, parent):
    """Create an evolving noise landscape with optional feedback loop.

    Generates a noise TOP feeding through a composite/feedback/level chain
    that produces continuously evolving abstract patterns.
    """
    from presets.noise_landscape import generate
    commands = generate({
        "resolution": resolution,
        "noise_type": noise_type,
        "feedback": feedback,
        "prefix": prefix,
        "parent": parent,
    })
    results = _execute_sequence(ctx, commands)
    _output(ctx, {"preset": "noise-landscape", "operations": len(results), "results": results},
            f"Created noise landscape ({len(results)} operations)")


@gen_group.command("glsl-shader")
@click.argument("shader_code", required=False, default=None)
@click.option("--file", "-f", "shader_file", type=click.Path(exists=True),
              help="Load GLSL code from a file")
@click.option("--name", "-n", default="glsl_custom", help="Operator name")
@click.option("--resolution", "-r", default="1920x1080", help="Output resolution WxH")
@click.option("--parent", "-p", default="/project1/workspace")
@click.pass_context
def glsl_shader(ctx, shader_code, shader_file, name, resolution, parent):
    """Create a GLSL TOP with custom shader code.

    Pass shader code as an argument or use --file to load from a .glsl file.
    If neither is given, a default animated plasma shader is used.
    """
    if shader_file:
        with open(shader_file, "r") as f:
            shader_code = f.read()

    from presets.glsl_shader import generate
    commands = generate({
        "shader_code": shader_code,
        "name": name,
        "resolution": resolution,
        "parent": parent,
    })
    results = _execute_sequence(ctx, commands)
    _output(ctx, {"preset": "glsl-shader", "operations": len(results), "results": results},
            f"Created GLSL shader '{name}' ({len(results)} operations)")


@gen_group.command("feedback-loop")
@click.option("--source", required=True, help="Source operator path to wrap in feedback")
@click.option("--decay", default=0.95, type=float, help="Feedback decay factor (0-1)")
@click.option("--blend-mode", default="Add",
              type=click.Choice(["Add", "Multiply", "Over", "Screen"]),
              help="How to blend source with feedback")
@click.option("--prefix", default="fb_loop", help="Name prefix for created operators")
@click.option("--parent", "-p", default="/project1/workspace")
@click.pass_context
def feedback_loop(ctx, source, decay, blend_mode, prefix, parent):
    """Wrap an existing operator in a feedback loop.

    Creates a feedback -> composite -> level -> null chain that continuously
    feeds back and decays, creating trailing/echo visual effects.
    """
    from presets.feedback_loop import generate
    commands = generate({
        "source": source,
        "decay": decay,
        "blend_mode": blend_mode,
        "prefix": prefix,
        "parent": parent,
    })
    results = _execute_sequence(ctx, commands)
    _output(ctx, {"preset": "feedback-loop", "operations": len(results), "results": results},
            f"Created feedback loop on {source} ({len(results)} operations)")


@gen_group.command("particle-system")
@click.option("--count", default=10000, type=int, help="Number of particles")
@click.option("--emitter", default="sphere",
              type=click.Choice(["sphere", "box", "grid", "point"]),
              help="Emitter shape")
@click.option("--prefix", default="particles", help="Name prefix for created operators")
@click.option("--parent", "-p", default="/project1/workspace")
@click.pass_context
def particle_system(ctx, count, emitter, prefix, parent):
    """Create a SOP-based particle system with instancing.

    Generates a geometry COMP with scattered particles, noise-driven animation,
    material, and render TOP for output.
    """
    from presets.particle_system import generate
    commands = generate({
        "count": count,
        "emitter": emitter,
        "prefix": prefix,
        "parent": parent,
    })
    results = _execute_sequence(ctx, commands)
    _output(ctx, {"preset": "particle-system", "operations": len(results), "results": results},
            f"Created particle system ({len(results)} operations)")


def _execute_sequence(ctx, commands):
    """Execute a list of JSON-RPC commands in order."""
    backend = ctx.obj["backend"]
    results = []
    for cmd in commands:
        result = backend.send_sync(cmd["method"], cmd["params"])
        results.append(result)
    return results


def _output(ctx, data, human_message=None):
    if ctx.obj.get("json"):
        click.echo(json.dumps(data, indent=2))
    elif human_message:
        click.echo(human_message)
