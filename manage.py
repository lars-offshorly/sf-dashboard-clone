import typer
from core.commands import templates_app

app = typer.Typer()

app.add_typer(templates_app, name="templates")

if __name__ == "__main__":
    app()
