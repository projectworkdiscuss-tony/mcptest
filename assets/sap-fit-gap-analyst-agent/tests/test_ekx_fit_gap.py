"""Test: agent calls ekx_fit_gap with sub-process URIs and classifies requirements."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import json
import pytest


@pytest.mark.asyncio
async def test_ekx_fit_gap_tool_loaded(mock_mcp_tools):
    """ekx_fit_gap tool must be present in loaded tools."""
    tool_names = [t.name for t in mock_mcp_tools]
    assert "ekx_fit_gap" in tool_names, f"ekx_fit_gap not in tools: {tool_names}"


@pytest.mark.asyncio
async def test_ekx_fit_gap_invocation(mock_mcp_tools):
    """Invoking ekx_fit_gap mock returns products and capabilities."""
    fit_gap_tool = next(t for t in mock_mcp_tools if t.name == "ekx_fit_gap")
    # Mock tools encode array params as JSON string
    result = await fit_gap_tool.ainvoke({
        "bp_uris": json.dumps(["https://rba.sap.com/bp/purchase-requisition-management"]),
        "business_challenge": "procurement requirements"
    })
    data = json.loads(result) if isinstance(result, str) else result
    assert "sub_processes" in data or "total_products" in data, f"Unexpected: {data}"


@pytest.mark.asyncio
async def test_fit_gap_mock_has_products(mock_mcp_tools):
    """ekx_fit_gap mock response must contain at least 2 products."""
    fit_gap_tool = next(t for t in mock_mcp_tools if t.name == "ekx_fit_gap")
    result = await fit_gap_tool.ainvoke({"bp_uris": json.dumps(["https://rba.sap.com/bp/test"])})
    data = json.loads(result) if isinstance(result, str) else result
    assert data.get("total_products", 0) >= 2


@pytest.mark.asyncio
async def test_classification_labels_defined():
    """CLASSIFICATION_LABELS must contain Fit, Partial Fit, and Gap."""
    from agent import CLASSIFICATION_LABELS
    assert "Fit" in CLASSIFICATION_LABELS
    assert "Partial Fit" in CLASSIFICATION_LABELS
    assert "Gap" in CLASSIFICATION_LABELS


@pytest.mark.asyncio
async def test_classification_estimated_suffix():
    """CLASSIFICATION_ESTIMATED_SUFFIX must be set for degraded mode labeling."""
    from agent import CLASSIFICATION_ESTIMATED_SUFFIX
    assert "estimated" in CLASSIFICATION_ESTIMATED_SUFFIX


@pytest.mark.asyncio
async def test_m3_log_achieved(mock_mcp_tools, caplog):
    """M3.achieved must be logged when classification content is present."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.INFO, logger="agent"):
        await agent._log_fit_gap_classification(
            "| Procurement | Fit | SAP S/4HANA MM | — | No | Configure MM module |"
        )
    assert any("M3.achieved" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_m3_log_missed(mock_mcp_tools, caplog):
    """M3.missed must be logged when no classification content present."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.WARNING, logger="agent"):
        await agent._log_fit_gap_classification("I could not process the request.")
    assert any("M3.missed" in r.message for r in caplog.records)
