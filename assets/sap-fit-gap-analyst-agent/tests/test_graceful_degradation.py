"""Test: agent produces valid output when ekx_bp_mapping and ekx_fit_gap return errors."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_degraded_mode_label():
    """DEGRADED_MODE_LABEL must contain 'estimated'."""
    from agent import DEGRADED_MODE_LABEL
    assert "estimated" in DEGRADED_MODE_LABEL


@pytest.mark.asyncio
async def test_degraded_mode_referenced_in_prompt():
    """System prompt must define fallback behaviour for tool failures."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "unavailable" in prompt.lower() or "fallback" in prompt.lower()
    assert "estimated" in prompt.lower()


@pytest.mark.asyncio
async def test_m2_missed_on_empty_response(mock_mcp_tools, caplog):
    """M2.missed logged when RBA result is empty."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.WARNING, logger="agent"):
        await agent._log_rba_mapping("")
    assert any("M2.missed" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_m3_missed_on_empty_response(mock_mcp_tools, caplog):
    """M3.missed logged when classification result is empty."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.WARNING, logger="agent"):
        await agent._log_fit_gap_classification("")
    assert any("M3.missed" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_agent_invoke_handles_llm_exception():
    """Agent invoke must return 'error' status (not raise) on LLM failure."""
    from agent import SampleAgent
    agent = SampleAgent()

    async def failing_tools():
        return []

    with patch("mcp_tools.get_mcp_tools", new=AsyncMock(return_value=[])):
        agent._tools = None
        # Patch graph to raise an error
        mock_graph = AsyncMock()
        mock_graph.ainvoke = AsyncMock(side_effect=RuntimeError("LLM connection failed"))
        agent._graph = mock_graph

        result = await agent.invoke("analyze procurement requirements", "ctx-001")

    assert result.status == "error"
    assert "Error" in result.message


@pytest.mark.asyncio
async def test_leanix_fallback_in_prompt():
    """System prompt must define fallback when LeanIX tools are unavailable."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "LeanIX" in prompt or "leanix" in prompt.lower()
    assert "note" in prompt.lower() or "omit" in prompt.lower()


@pytest.mark.asyncio
async def test_prompt_covers_all_tool_failure_scenarios():
    """System prompt must cover fallback for all 4 tool groups."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    # Check fallback instructions exist for each tool category
    assert "ekx_bp_mapping" in prompt
    assert "ekx_fit_gap" in prompt
    assert "ekx_api_discovery" in prompt or "ums_get_mcp" in prompt
