"""CLI entry point for the agent orchestrator."""

import argparse
import os
import sys
import yaml

from src.common.config import Config
from src.common.logging import configure_logging
from src.sdk.client import OrchestratorClient


def handle_init(args) -> int:
    print(f"Initializing project: {args.name}")
    return 0


def handle_deploy(args, config: Config) -> int:
    print(f"Deploying agent from manifest: {args.manifest}")
    
    if not os.path.exists(args.manifest):
        print(f"Error: Manifest file not found: {args.manifest}", file=sys.stderr)
        return 1

    try:
        with open(args.manifest, "r", encoding="utf-8") as f:
            manifest_data = yaml.safe_load(f)
    except Exception as e:
        print(f"Error parsing manifest: {e}", file=sys.stderr)
        return 1

    if not isinstance(manifest_data, dict):
        print("Error: Manifest must be a YAML dictionary", file=sys.stderr)
        return 1

    name = manifest_data.get("name")
    agent_type = manifest_data.get("agent_type")
    config_data = manifest_data.get("config", {})

    if not name or not agent_type:
        print("Error: Manifest must contain both 'name' and 'agent_type'", file=sys.stderr)
        return 1

    api_url = config.get("api.url") or os.getenv("AO_API_URL")
    api_key = config.get("api.key") or os.getenv("AO_API_KEY")

    client = OrchestratorClient(base_url=api_url, api_key=api_key)

    try:
        response = client.register_agent(name, agent_type, config_data)
        if "error" in response:
            print(f"Deployment failed: {response.get('message', 'Unknown error')} (Code: {response.get('error')})", file=sys.stderr)
            return 1
        print(f"Successfully deployed agent: {response.get('agent_id')}")
        return 0
    except Exception as e:
        print(f"Error contacting orchestrator: {e}", file=sys.stderr)
        return 1


def handle_status(args) -> int:
    print("Checking agent status...")
    return 0


def handle_logs(args) -> int:
    print(f"Fetching logs for agent: {args.agent_id}")
    return 0


def cli():
    parser = argparse.ArgumentParser(description="Agent Orchestrator CLI")
    parser.add_argument("--config", "-c", help="Path to config file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    init_parser = subparsers.add_parser("init", help="Initialize a new project")
    init_parser.add_argument("name", help="Project name")

    deploy_parser = subparsers.add_parser("deploy", help="Deploy an agent")
    deploy_parser.add_argument("manifest", help="Path to agent manifest file")

    status_parser = subparsers.add_parser("status", help="Show agent status")
    status_parser.add_argument("--watch", "-w", action="store_true", help="Watch mode")

    logs_parser = subparsers.add_parser("logs", help="View agent logs")
    logs_parser.add_argument("agent_id", help="Agent ID")
    logs_parser.add_argument("--tail", "-t", type=int, default=50, help="Number of lines")

    args = parser.parse_args()

    if args.verbose:
        configure_logging("DEBUG")
    else:
        configure_logging("INFO")

    config = Config(args.config)

    if args.command == "init":
        sys.exit(handle_init(args))
    elif args.command == "deploy":
        sys.exit(handle_deploy(args, config))
    elif args.command == "status":
        sys.exit(handle_status(args))
    elif args.command == "logs":
        sys.exit(handle_logs(args))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    cli()
