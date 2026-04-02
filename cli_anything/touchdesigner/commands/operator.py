"""Operator management commands: create, delete, list, info."""

import click

from ..utils.op_types import ALL_OP_TYPES, FAMILY_NAMES, validate_op_type


@click.group("op")
def operator_group():
    """Create, delete, and inspect TouchDesigner operators."""
    pass


@operator_group.command("create")
@click.argument("op_type", callback=validate_op_type)
@click.option("--name", "-n", default=None, help="Operator name (auto-generated if omitted)")
@click.option("--parent", "-p", default="/project1/workspace",
              help="Parent container path")
@click.pass_context
def create_op(ctx, op_type, name, parent):
    """Create a new operator. OP_TYPE examples: noiseTOP, feedbackTOP, glslTOP, sphereSOP."""
    backend = ctx.obj["backend"]
    params = {"op_type": op_type, "parent": parent}
    if name:
        params["name"] = name
    result = backend.send_sync("create_op", params)
    _output(ctx, result, f"Created {result['type']} at {result['path']}")


@operator_group.command("delete")
@click.argument("path")
@click.pass_context
def delete_op(ctx, path):
    """Delete an operator by its path."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("delete_op", {"path": path})
    _output(ctx, result, f"Deleted {result['deleted']}")


@operator_group.command("list")
@click.option("--parent", "-p", default="/project1/workspace",
              help="Parent container to list")
@click.option("--family", "-f", type=click.Choice(FAMILY_NAMES, case_sensitive=True),
              default=None, help="Filter by operator family")
@click.pass_context
def list_ops(ctx, parent, family):
    """List operators in a container."""
    backend = ctx.obj["backend"]
    params = {"parent": parent}
    if family:
        params["family"] = family
    result = backend.send_sync("list_ops", params)
    _output(ctx, result, _format_op_list(result))


@operator_group.command("info")
@click.argument("path")
@click.pass_context
def get_op_info(ctx, path):
    """Get detailed info about an operator including all parameters."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("get_op", {"path": path})
    _output(ctx, result, _format_op_detail(result))


@operator_group.command("types")
@click.pass_context
def list_types(ctx):
    """List all available operator types."""
    from ..utils.op_types import OP_FAMILIES
    import json
    if ctx.obj.get("json"):
        click.echo(json.dumps({"op_types": OP_FAMILIES}, indent=2))
    else:
        for family, types in sorted(OP_FAMILIES.items()):
            click.echo(f"\n{family}:")
            for t in types:
                click.echo(f"  {t}")


def _format_op_list(result):
    lines = [f"Operators ({result['count']}):"]
    for op in result["operators"]:
        lines.append(f"  {op['path']}  ({op['type']}, {op['family']})")
    return "\n".join(lines) if result["count"] > 0 else "No operators found."


def _format_op_detail(result):
    lines = [
        f"{result['name']} ({result['type']})",
        f"  Path: {result['path']}",
        f"  Family: {result['family']}",
        f"  Position: ({result['x']}, {result['y']})",
    ]
    if result.get("inputs"):
        lines.append(f"  Inputs: {', '.join(result['inputs'])}")
    if result.get("outputs"):
        lines.append(f"  Outputs: {', '.join(result['outputs'])}")
    if result.get("parameters"):
        lines.append(f"  Parameters ({len(result['parameters'])}):")
        for name, info in list(result["parameters"].items())[:20]:
            lines.append(f"    {name} = {info.get('value', '?')}")
        if len(result["parameters"]) > 20:
            lines.append(f"    ... and {len(result['parameters']) - 20} more")
    return "\n".join(lines)


def _output(ctx, data, human_message=None):
    import json
    if ctx.obj.get("json"):
        click.echo(json.dumps(data, indent=2))
    elif human_message:
        click.echo(human_message)
