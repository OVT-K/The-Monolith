"""AgentRootScanner — discovers create_*_agent factories in registered project folders."""

import importlib.util
import inspect
import logging
import sys
from pathlib import Path
from typing import Callable

from agno.agent import Agent

from agent_factory import register_plugin_agent, unregister_plugin_agents

logger = logging.getLogger(__name__)


class AgentRootScanner:
    """Scans a directory for Python modules that expose create_*_agent() factories."""

    def scan_and_register(self, root: Path, label: str = "") -> int:
        """
        Scan `root` for agent modules and register them in agent_factory.
        Returns the count of successfully registered agents.
        Only call with paths from the trusted allowlist (workspace.db / agent_roots).
        """
        if not root.exists() or not root.is_dir():
            logger.warning("AgentRootScanner: path does not exist: %s", root)
            return 0

        slug = label.lower().replace(" ", "_") or root.name.lower().replace(" ", "_")
        unregister_plugin_agents(f"{slug}/")

        count = 0
        candidates = list(root.glob("agents/*.py")) + list(root.glob("*.py"))

        for module_path in candidates:
            if module_path.name.startswith("_"):
                continue
            factories = self._load_factories(module_path, slug)
            for name, factory in factories.items():
                register_plugin_agent(name, factory)
                count += 1
                logger.info("Registered plugin agent: %s from %s", name, module_path)

        return count

    def _load_factories(self, module_path: Path, namespace: str) -> dict[str, Callable[[], Agent]]:
        factories: dict[str, Callable[[], Agent]] = {}
        module_name = f"_plugin_{namespace}_{module_path.stem}"

        if module_name in sys.modules:
            del sys.modules[module_name]

        try:
            spec = importlib.util.spec_from_file_location(module_name, str(module_path))
            if spec is None or spec.loader is None:
                return factories
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception as exc:
            logger.warning("Failed to load %s: %s", module_path, exc)
            return factories

        for attr_name in dir(module):
            if not attr_name.startswith("create_") or not attr_name.endswith("_agent"):
                continue
            attr = getattr(module, attr_name)
            if not callable(attr):
                continue
            sig = inspect.signature(attr)
            if len(sig.parameters) > 0:
                continue
            agent_slug = attr_name[len("create_"):-len("_agent")]
            namespaced = f"{namespace}/{agent_slug}"
            factories[namespaced] = attr

        return factories
