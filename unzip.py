import typer
from typing import Annotated, Optional
from textual_helper import run

app = typer.Typer(no_args_is_help=True)

@app.command()
def unzip(input: str, destiny: Annotated[str, typer.Option("--destiny", "-d", help="The destiny path to the exported .zip")]):
    run(input, destiny)

if __name__ == "__main__":
    app()
