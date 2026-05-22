"""Test: agent calls LeanIX tools and includes landscape context in output."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import json
import pytest


@pytest.mark.asyncio
async def test_leanix_search_tool_loaded(mock_mcp_tools):
    """leanix_search_fact_sheet_by_name must be in loaded tools."""
    names = [t.name for t in mock_mcp_tools]
    assert "leanix_search_fact_sheet_by_name" in names


@pytest.mark.asyncio
async def test_leanix_get_applications_tool_loaded(mock_mcp_tools):
    """leanix_get_applications must be in loaded tools."""
    names = [t.name for t in mock_mcp_tools]
    assert "leanix_get_applications" in names


@pytest.mark.asyncio
async def test_leanix_get_fact_sheet_details_tool_loaded(mock_mcp_tools):
    """leanix_get_fact_sheet_details must be in loaded tools."""
    names = [t.name for t in mock_mcp_tools]
    assert "leanix_get_fact_sheet_details" in names


@pytest.mark.asyncio
async def test_leanix_get_initiatives_tool_loaded(mock_mcp_tools):
    """leanix_get_initiatives must be in loaded tools."""
    names = [t.name for t in mock_mcp_tools]
    assert "leanix_get_initiatives" in names


@pytest.mark.asyncio
async def test_leanix_search_returns_capabilities(mock_mcp_tools):
    """leanix_search_fact_sheet_by_name mock must return Business Capability fact sheets."""
    tool = next(t for t in mock_mcp_tools if t.name == "leanix_search_fact_sheet_by_name")
    result = await tool.ainvoke({"name": "Procurement", "fact_sheet_type": "BusinessCapability"})
    data = json.loads(result) if isinstance(result, str) else result
    assert "data" in data
    assert len(data["data"]) >= 1


@pytest.mark.asyncio
async def test_leanix_get_applications_returns_apps(mock_mcp_tools):
    """leanix_get_applications mock must return applications with lifecycle status."""
    tool = next(t for t in mock_mcp_tools if t.name == "leanix_get_applications")
    result = await tool.ainvoke({})
    data = json.loads(result) if isinstance(result, str) else result
    assert "data" in data
    assert len(data["data"]) >= 2
    for app in data["data"]:
        assert "lifecycle" in app


@pytest.mark.asyncio
async def test_leanix_landscape_tools_referenced_in_prompt():
    """System prompt must instruct use of all 4 LeanIX tools."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    for tool in ["leanix_search_fact_sheet_by_name", "leanix_get_applications",
                 "leanix_get_fact_sheet_details", "leanix_get_initiatives"]:
        assert tool in prompt, f"{tool} not referenced in system prompt"


@pytest.mark.asyncio
async def test_leanix_get_fact_sheet_details_returns_details(mock_mcp_tools):
    """leanix_get_fact_sheet_details mock must return app details with fit fields."""
    tool = next(t for t in mock_mcp_tools if t.name == "leanix_get_fact_sheet_details")
    result = await tool.ainvoke({
        "fact_sheet_ids": json.dumps(["app-001-s4hana"]),
        "fact_sheet_type": "Application"
    })
    data = json.loads(result) if isinstance(result, str) else result
    assert "result" in data
    assert len(data["result"]) >= 1
