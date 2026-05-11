from urllib.parse import urlparse


def get_description() -> str:
    try:
        with open("description.md") as f:
            description = f.read()
    except FileNotFoundError:
        description = ""

    return description


def traces_sampler(ctx):
    if ctx.get("asgi_scope", {}).get("path", "").startswith("/api/v1/healthcheck/"):
        return 0
    return 0.1
