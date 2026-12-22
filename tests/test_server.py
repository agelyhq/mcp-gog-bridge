"""Scenarios for the server surface itself: which tools exist and what they accept.

The schema is the first line of validation: an account outside the enum is
refused by the client's own MCP library before this server sees it. These tests
pin what the two schemas advertise so a drift shows up here first.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fastmcp import Client

EXPECTED_TOOLS = {"gog_run", "gog_help"}


async def _tools(client: Client) -> dict[str, Any]:
    async with client:
        listed = await client.list_tools()
    return {tool.name: tool for tool in listed}


async def test_server_exposes_exactly_two_tools(client: Client) -> None:
    listed = await _tools(client)

    assert set(listed) == EXPECTED_TOOLS


async def test_server_gog_run_schema_takes_account_args_and_optional_stdin(client: Client) -> None:
    schema = (await _tools(client))["gog_run"].inputSchema

    assert set(schema["required"]) == {"account", "args"}
    assert schema["properties"]["account"]["enum"] == ["perso", "work"]
    assert schema["properties"]["args"]["type"] == "array"
    assert schema["properties"]["args"]["items"] == {"type": "string"}
    assert "stdin" in schema["properties"]
    assert "stdin" not in schema["required"]


async def test_server_gog_help_schema_takes_optional_args_only(client: Client) -> None:
    schema = (await _tools(client))["gog_help"].inputSchema

    assert list(schema["properties"]) == ["args"]
    assert not schema.get("required")
    assert schema["properties"]["args"]["type"] == "array"
    assert schema["properties"]["args"]["default"] == []


async def test_server_descriptions_name_the_policy_and_the_report_shape(client: Client) -> None:
    """The docstrings are what the calling model reads; they must say what is refused."""
    listed = await _tools(client)

    run_description = listed["gog_run"].description or ""
    assert "exit_code" in run_description
    assert "--no-input" in run_description
    for refused in ("auth", "--account", "--home", "--access-token", "newline"):
        assert refused in run_description, refused
    assert "GOG_HELP=full" in (listed["gog_help"].description or "")
