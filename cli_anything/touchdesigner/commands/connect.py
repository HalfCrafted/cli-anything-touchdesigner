"""Connection commands: wire connect, disconnect, list."""

import json

import click


@click.group("wire")
def connect_group():
    """Wire and unwire operator connections."""
    pass


@connect_group.command("connect")
@click.argument("source")
@click.argument("target")
@click.option("--output-index", "-o", default=0, type=int,
              help="Source output connector index")
@click.option("--input-index", "-i", default=0, type=int,
              help="Target input connector index")
@click.pass_context
def wire_connect(ctx, source, target, output_index, input_index):
    """Connect SOURCE operator output to TARGET operator input."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("connect", {
        "source": source,
        "target": target,
        "output_index": output_index,
        "input_index": input_index,
    })
    _output(ctx, result, f"Connected: {result['connected']}")


@connect_group.command("disconnect")
@click.argument("path")
@click.option("--input-index", "-i", default=0, type=int,
              help="Input connector index to disconnect")
@click.pass_context
def wire_disconnect(ctx, path, input_index):
    """Disconnect an operator's input."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("disconnect", {
        "path": path, "input_index": input_index,
    })
    _output(ctx, result, f"Disconnected: {result['disconnected']}")


@connect_group.command("list")
@click.option("--parent", "-p", default="/project1/workspace",
              help="Parent container to inspect")
@click.pass_context
def list_connections(ctx, parent):
    """List all connections in a container."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("list_connections", {"parent": parent})
    _output(ctx, result, _format_connections(result))


def _format_connections(result):
    conns = result["connections"]
    if not conns:
        return "No connections."
    lines = [f"Connections ({len(conns)}):"]
    for c in conns:
        lines.append(f"  {c['source']} -> {c['target']} (input {c['input_index']})")
    return "\n".join(lines)


def _output(ctx, data, human_message=None):
    if ctx.obj.get("json"):
        click.echo(json.dumps(data, indent=2))
    elif human_message:
        click.echo(human_message)
