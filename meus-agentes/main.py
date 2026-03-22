"""Alias entry point — runs the Agent Workspace Platform."""
from agent_os import app  # noqa: F401 — re-exported for uvicorn CLI

if __name__ == "__main__":
    import runpy
    runpy.run_module("agent_os", run_name="__main__")
