"""Quick CLI to test an agent from the terminal."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_factory import get_agent, all_agents


def main() -> None:
    agents = all_agents()
    print("Available agents:", ", ".join(agents.keys()))

    if len(sys.argv) < 2:
        print("Usage: uv run scripts/run_agent.py <agent_name> [message]")
        sys.exit(1)

    agent_name = sys.argv[1]
    message = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Hello! What can you do?"

    try:
        agent = get_agent(agent_name)
    except KeyError:
        print(f"Agent '{agent_name}' not found. Available: {', '.join(agents.keys())}")
        sys.exit(1)

    print(f"\n--- Running {agent_name} ---")
    agent.print_response(message, stream=False)


if __name__ == "__main__":
    main()
