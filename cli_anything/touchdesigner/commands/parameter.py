"""Parameter control commands: set, get, pulse."""

import json

import click


@click.group("param")
def param_group():
    """Get and set operator parameters."""
    pass


@param_group.command("set")
@click.argument("path")
@click.argument("name")
@click.argument("value")
@click.pass_context
def set_param(ctx, path, name, value):
    """Set a parameter value. PATH is operator path, NAME is param name."""
    # Auto-detect numeric values
    parsed = _parse_value(value)
    backend = ctx.obj["backend"]
    result = backend.send_sync("set_param", {
        "path": path, "name": name, "value": parsed,
    })
    _output(ctx, result, f"Set {result['param']} = {result['value']} on {result['path']}")


@param_group.command("get")
@click.argument("path")
@click.argument("name")
@click.pass_context
def get_param(ctx, path, name):
    """Get a parameter's current value."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("get_param", {"path": path, "name": name})
    _output(ctx, result, f"{result['param']} = {result['value']}")


@param_group.command("pulse")
@click.argument("path")
@click.argument("name")
@click.pass_context
def pulse_param(ctx, path, name):
    """Pulse a parameter (trigger a one-shot action)."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("pulse_param", {"path": path, "name": name})
    _output(ctx, result, f"Pulsed {result['pulsed']} on {result['path']}")


def _parse_value(value):
    """Try to parse as number, fall back to string."""
    try:
        f = float(value)
        return int(f) if f == int(f) else f
    except ValueError:
        if value.lower() == "true":
            return True
        if value.lower() == "false":
            return False
        return value


def _output(ctx, data, human_message=None):
    if ctx.obj.get("json"):
        click.echo(json.dumps(data, indent=2))
    elif human_message:
        click.echo(human_message)
