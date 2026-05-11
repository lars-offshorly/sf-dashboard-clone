from fastapi import FastAPI


def apply_healthcheck(app: FastAPI):
    @app.get("/healthcheck/", tags=["healthcheck"])
    def healthcheck() -> str:
        return "OK"
