"""Test: agent calls ekx_bp_mapping and extracts E2E process + sub-process URIs."""
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_ekx_bp_mapping_tool_loaded(mock_mcp_tools):
    """ekx_bp_mapping tool must be present in the loaded tool list."""
    tool_names = [t.name for t in mock_mcp_tools]
    assert "ekx_bp_mapping" in tool_names, f"ekx_bp_mapping not found in tools: {tool_names}"


@pytest.mark.asyncio
async def test_ekx_bp_mapping_invocation(mock_mcp_tools):
    """Invoking ekx_bp_mapping mock tool returns an E2E process structure."""
    bp_tool = next(t for t in mock_mcp_tools if t.name == "ekx_bp_mapping")
    result = await bp_tool.ainvoke({"query": "procurement requirements for SAP S/4HANA"})
    import json
    data = json.loads(result) if isinstance(result, str) else result
    assert "primary_e2e" in data or "summary" in data, f"Unexpected response: {data}"


@pytest.mark.asyncio
async def test_agent_uses_ekx_bp_mapping_in_prompt(mock_mcp_tools):
    """Agent system prompt must instruct use of ekx_bp_mapping tool."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "ekx_bp_mapping" in prompt, "System prompt must reference ekx_bp_mapping tool"


@pytest.mark.asyncio
async def test_rba_mapping_constant():
    """RBA_MAPPING_TOOL constant must be set to ekx_bp_mapping."""
    from agent import RBA_MAPPING_TOOL
    assert RBA_MAPPING_TOOL == "ekx_bp_mapping"


@pytest.mark.asyncio
async def test_m2_log_achieved(mock_mcp_tools, caplog):
    """M2.achieved must be logged when RBA content is present in response."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.INFO, logger="agent"):
        await agent._log_rba_mapping("The E2E process is Source to Pay with business architecture hierarchy.")
    assert any("M2.achieved" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_m2_log_missed(mock_mcp_tools, caplog):
    """M2.missed must be logged when no RBA content is in response."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.WARNING, logger="agent"):
        await agent._log_rba_mapping("I could not find any relevant information.")
    assert any("M2.missed" in r.message for r in caplog.records)
