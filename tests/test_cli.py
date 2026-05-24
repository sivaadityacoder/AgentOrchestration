import pytest
import os
import yaml
from unittest.mock import MagicMock, patch
from src.cli.main import handle_init, handle_deploy, handle_status, handle_logs
from src.common.config import Config


class MockArgs:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


def test_handle_init():
    args = MockArgs(name="test-project")
    assert handle_init(args) == 0


def test_handle_status():
    args = MockArgs()
    assert handle_status(args) == 0


def test_handle_logs():
    args = MockArgs(agent_id="agent-123")
    assert handle_logs(args) == 0


def test_handle_deploy_nonexistent_manifest():
    config = Config()
    args = MockArgs(manifest="nonexistent.yaml")
    assert handle_deploy(args, config) == 1


def test_handle_deploy_malformed_manifest(tmp_path):
    manifest_file = tmp_path / "manifest.yaml"
    manifest_file.write_text("name: : : malformed")
    
    config = Config()
    args = MockArgs(manifest=str(manifest_file))
    assert handle_deploy(args, config) == 1


def test_handle_deploy_invalid_type_manifest(tmp_path):
    manifest_file = tmp_path / "manifest.yaml"
    manifest_file.write_text("- item1\n- item2")  # List, not dict
    
    config = Config()
    args = MockArgs(manifest=str(manifest_file))
    assert handle_deploy(args, config) == 1


def test_handle_deploy_missing_fields(tmp_path):
    manifest_file = tmp_path / "manifest.yaml"
    manifest_file.write_text("name: only-name\nconfig: {}")
    
    config = Config()
    args = MockArgs(manifest=str(manifest_file))
    assert handle_deploy(args, config) == 1


@patch("src.cli.main.OrchestratorClient")
def test_handle_deploy_success(MockClient, tmp_path):
    manifest_file = tmp_path / "manifest.yaml"
    manifest_file.write_text("name: test-agent\nagent_type: test-type\nconfig:\n  key: value")
    
    mock_client_instance = MagicMock()
    mock_client_instance.register_agent.return_value = {"agent_id": "agent-123"}
    MockClient.return_value = mock_client_instance

    config = Config()
    args = MockArgs(manifest=str(manifest_file))
    assert handle_deploy(args, config) == 0
    mock_client_instance.register_agent.assert_called_once_with("test-agent", "test-type", {"key": "value"})


@patch("src.cli.main.OrchestratorClient")
def test_handle_deploy_api_error(MockClient, tmp_path):
    manifest_file = tmp_path / "manifest.yaml"
    manifest_file.write_text("name: test-agent\nagent_type: test-type")
    
    mock_client_instance = MagicMock()
    mock_client_instance.register_agent.return_value = {"error": 500, "message": "Internal error"}
    MockClient.return_value = mock_client_instance

    config = Config()
    args = MockArgs(manifest=str(manifest_file))
    assert handle_deploy(args, config) == 1


@patch("src.cli.main.OrchestratorClient")
def test_handle_deploy_connection_error(MockClient, tmp_path):
    manifest_file = tmp_path / "manifest.yaml"
    manifest_file.write_text("name: test-agent\nagent_type: test-type")
    
    mock_client_instance = MagicMock()
    mock_client_instance.register_agent.side_effect = Exception("Connection refused")
    MockClient.return_value = mock_client_instance

    config = Config()
    args = MockArgs(manifest=str(manifest_file))
    assert handle_deploy(args, config) == 1
