"""Main CLI entry point for cli-anything-touchdesigner."""

import json
import sys

import click

from .utils.td_backend import get_backend, DEFAULT_HOST, DEFAULT_PORT
from .utils.errors import TDConnectionError, TDCommandError, TDTimeoutError
from .commands.operator import operator_group
from .commands.connect import connect_group
from .commands.parameter import param_group
from .commands.project import project_group


@click.group(invoke_without_command=True)
@click.option("--host", default=DEFAULT_HOST, envvar="TD_HOST",
              help="TouchDesigner host address")
@click.option("--port", default=DEFAULT_PORT, type=int, envvar="TD_PORT",
              help="TouchDesigner WebSocket port")
@click.option("--json", "output_json", is_flag=True, default=False,
              help="Output structured JSON for agent consumption")
@click.version_option("0.1.0", prog_name="cli-anything-touchdesigner")
@click.pass_context
def cli(ctx, host, port, output_json):
    """CLI-Anything TouchDesigner Bridge.

    Control a running TouchDesigner instance to create generative
    and procedural art visuals. Requires TouchDesigner running with
    the claude_bridge Web Server DAT on the specified port.

    \b
    Quick start:
      cli-anything-touchdesigner project status --json
      cli-anything-touchdesigner op create noiseTOP --name my_noise --json
      cli-anything-touchdesigner gen noise-landscape --json
    """
    ctx.ensure_object(dict)
    ctx.obj["host"] = host
    ctx.obj["port"] = port
    ctx.obj["json"] = output_json
    ctx.obj["backend"] = get_backend(host, port)

    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


# Register command groups
cli.add_command(operator_group, "op")
cli.add_command(connect_group, "wire")
cli.add_command(param_group, "param")
cli.add_command(project_group, "project")

# Generative commands imported lazily to avoid circular imports
try:
    from .commands.generative import gen_group
    cli.add_command(gen_group, "gen")
except ImportError:
    pass


@cli.command("exec")
@click.argument("code")
@click.option("--eval", "use_eval", is_flag=True, default=False,
              help="Use eval() instead of exec() to return a value")
@click.pass_context
def execute_python(ctx, code, use_eval):
    """Execute arbitrary Python code inside TouchDesigner.

    Advanced escape hatch for operations not covered by structured commands.
    """
    backend = ctx.obj["backend"]
    result = backend.send_sync("execute_python", {
        "code": code, "eval": use_eval,
    })
    _output(ctx, result, result.get("result", "Executed."))


def _output(ctx, data, human_message=None):
    if ctx.obj.get("json"):
        click.echo(json.dumps(data, indent=2))
    elif human_message:
        click.echo(human_message)


def main():
    try:
        cli(auto_envvar_prefix="TD")
    except TDConnectionError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except TDCommandError as e:
        click.echo(f"TD Error: {e}", err=True)
        if e.data:
            click.echo(f"Details: {e.data}", err=True)
        sys.exit(1)
    except TDTimeoutError as e:
        click.echo(f"Timeout: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
