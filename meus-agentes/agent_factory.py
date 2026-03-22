import os
import importlib
import inspect
from pathlib import Path
from typing import Callable
from agno.agent import Agent

from agents.qa_agent import create_qa_agent
from agents.research_agent import create_research_agent
from agents.doc_agent import create_doc_agent
from agents.task_agent import create_task_agent
from agents.idea_validator import create_idea_validator
from agents.roadmap_agent import create_roadmap_agent
from agents.learning_agent import create_learning_agent

from config.settings import settings
from skills.vault_tools import VaultTools

# Initialize VaultTools
vault_tools = VaultTools(str(settings.VAULT_PATH))

# Define common tool sets
VAULT_READ_TOOLS = [vault_tools.search_notes, vault_tools.read_note, vault_tools.list_recent_notes]
VAULT_WRITE_TOOLS = [vault_tools.write_note]
FULL_VAULT_TOOLS = VAULT_READ_TOOLS + VAULT_WRITE_TOOLS

_CORE_REGISTRY: dict[str, Callable[[], Agent]] = {
    "qa": lambda: create_qa_agent(tools=VAULT_READ_TOOLS),
    "research": lambda: create_research_agent(tools=FULL_VAULT_TOOLS),
    "doc": lambda: create_doc_agent(tools=VAULT_WRITE_TOOLS),
    "task": lambda: create_task_agent(tools=FULL_VAULT_TOOLS),
    "idea_validator": create_idea_validator,
    "roadmap": create_roadmap_agent,
    "learning": lambda: create_learning_agent(tools=FULL_VAULT_TOOLS),
}

_plugin_registry: dict[str, Callable[[], Agent]] = {}
_category_registry: dict[str, str] = { k: "Core" for k in _CORE_REGISTRY.keys() }


def register_plugin_agent(name: str, factory: Callable[[], Agent]) -> None:
    _plugin_registry[name] = factory


def unregister_plugin_agents(prefix: str) -> None:
    keys = [k for k in _plugin_registry if k.startswith(prefix)]
    for k in keys:
        del _plugin_registry[k]


def get_agent(name: str) -> Agent:
    if name in _CORE_REGISTRY:
        return _CORE_REGISTRY[name]()
    if name in _plugin_registry:
        return _plugin_registry[name]()
    raise KeyError(f"Agent '{name}' not found in core or plugin registry.")


def all_agents() -> dict[str, Callable[[], Agent]]:
    merged = dict(_CORE_REGISTRY)
    merged.update(_plugin_registry)
    return merged


def core_agent_names() -> list[str]:
    return list(_CORE_REGISTRY.keys())


def plugin_agent_names() -> list[str]:
    return list(_plugin_registry.keys())

def get_categorized_agents() -> dict[str, list[str]]:
    """Returns a dict mapping category name to list of agent names."""
    categories = {}
    for name in all_agents().keys():
        cat = _category_registry.get(name, "Plugins").capitalize()
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(name)
    return categories

def discover_agents():
    """Dynamically discover and register agents from the agents/ directory and subdirectories."""
    agents_dir = Path(__file__).parent / "agents"
    for py_file in agents_dir.rglob("*.py"):
        if py_file.name.startswith("__"):
            continue
        
        rel_path = py_file.relative_to(agents_dir.parent)
        module_name = str(rel_path).replace(os.sep, ".").replace(".py", "")
        
        try:
            module = importlib.import_module(module_name)
            for name, obj in inspect.getmembers(module):
                if inspect.isfunction(obj) and obj.__name__.startswith("create_") and obj.__name__.endswith("_agent"):
                    agent_key = obj.__name__[len("create_"):-len("_agent")]
                    if agent_key in _CORE_REGISTRY:
                        continue
                    
                    def make_factory(func=obj):
                        # Some factories take `tools=[]`, some don't. We just call it with no args and let the defaults handle it.
                        return lambda: func()
                    
                    category = rel_path.parts[0] if len(rel_path.parts) > 1 else "Plugins"
                    _category_registry[agent_key] = category
                    register_plugin_agent(agent_key, make_factory())
        except Exception as e:
            print(f"Error loading agent module {module_name}: {e}")

# Discover all newly generated agents dynamically
discover_agents()

