"""Project management commands: status, save."""

import json

import click


@click.group("project")
def project_group():
    """Project status and management."""
    pass


@project_group.command("status")
@click.pass_context
def project_status(ctx):
    """Check connection status and project info."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("status", {})
    _output(ctx, result, _format_status(result))


@project_group.command("save")
@click.argument("path", required=False, default=None)
@click.pass_context
def project_save(ctx, path):
    """Save the current project. Optionally specify a save path."""
    backend = ctx.obj["backend"]
    params = {"path": path} if path else {}
    result = backend.send_sync("save_project", params)
    _output(ctx, result, f"Saved '{result['saved']}' to {result['path']}")


@project_group.command("ping")
@click.pass_context
def project_ping(ctx):
    """Ping TouchDesigner to check connectivity."""
    backend = ctx.obj["backend"]
    result = backend.send_sync("ping", {})
    _output(ctx, result, "Pong! TouchDesigner is responding.")


def _format_status(result):
    return (
        f"TouchDesigner {result.get('version', '?')}\n"
        f"  Project: {result.get('project', '?')}\n"
        f"  FPS: {result.get('fps', '?')}\n"
        f"  Frame: {result.get('frame', '?')}\n"
        f"  Workspace operators: {result.get('workspace_ops', 0)}"
    )


def _output(ctx, data, human_message=None):
    if ctx.obj.get("json"):
        click.echo(json.dumps(data, indent=2))
    elif human_message:
        click.echo(human_message)
