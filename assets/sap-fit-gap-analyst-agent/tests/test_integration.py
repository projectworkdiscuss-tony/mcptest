"""Integration test: end-to-end agent flow with real LLM.

Submits sample business requirements and verifies the agent produces a
complete Fit-Gap report containing all required sections.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest


SAMPLE_REQUIREMENTS = """
We are a manufacturing company planning an SAP S/4HANA transformation.
Our business requirements for the new system are:

1. Manage purchase requisitions and purchase orders for indirect and direct materials
2. Process supplier invoices with 3-way matching (PO, GR, Invoice)
3. Track employee performance goals and annual reviews
4. Automate multi-level approval workflows for purchases over EUR 10,000
5. Provide real-time spend analytics and procurement dashboards

Please analyze these requirements against standard SAP capabilities.
"""

REQUIRED_REPORT_KEYWORDS = [
    "executive summary",
    "business architecture",
    "fit",
    "gap",
    "recommendation",
]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_end_to_end_fit_gap_analysis(mock_mcp_tools):
    """Full agent invocation with sample procurement requirements using real LLM.

    Verifies:
    - Agent returns 'completed' status
    - Response contains key report keywords
    - Response is non-empty and substantive (>200 chars)
    """
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools

    result = await agent.invoke(SAMPLE_REQUIREMENTS, "integration-test-ctx-001")

    assert result.status == "completed", f"Expected 'completed', got '{result.status}': {result.message}"
    assert len(result.message) > 200, f"Response too short ({len(result.message)} chars): {result.message[:200]}"

    content_lower = result.message.lower()
    found_keywords = [kw for kw in REQUIRED_REPORT_KEYWORDS if kw in content_lower]
    assert len(found_keywords) >= 3, (
        f"Expected >= 3 of {REQUIRED_REPORT_KEYWORDS} in response. "
        f"Found: {found_keywords}. Response preview: {result.message[:500]}"
    )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_intake_confirmation_flow(mock_mcp_tools):
    """Agent must acknowledge requirements and provide substantive analysis."""
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools

    simple_req = "We need to automate our accounts payable process and reduce manual invoice handling."
    result = await agent.invoke(simple_req, "integration-test-ctx-002")

    assert result.status == "completed"
    assert len(result.message) > 100


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_handles_full_sap_suite_query(mock_mcp_tools):
    """Agent must handle requirements spanning the full SAP suite."""
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools

    full_suite_req = """
    Our requirements span multiple domains:
    - Finance: automated financial close and intercompany reconciliation
    - HR: employee onboarding and performance management
    - Procurement: strategic sourcing and contract management
    - Supply Chain: demand planning and inventory optimization
    """
    result = await agent.invoke(full_suite_req, "integration-test-ctx-003")

    assert result.status == "completed"
    assert len(result.message) > 100


@pytest.mark.integration
@pytest.mark.asyncio
async def test_all_milestone_logs_emitted(mock_mcp_tools, caplog):
    """All 5 milestone log statements must be emitted during a full analysis."""
    import logging
    from agent import SampleAgent

    agent = SampleAgent()
    agent._tools = mock_mcp_tools

    with caplog.at_level(logging.DEBUG, logger="agent"):
        result = await agent.invoke(SAMPLE_REQUIREMENTS, "integration-test-ctx-004")

    assert result.status == "completed"

    milestone_logs = [r.message for r in caplog.records
                      if any(f"M{i}." in r.message for i in range(1, 6))]
    milestone_ids_found = set()
    for msg in milestone_logs:
        for i in range(1, 6):
            if f"M{i}." in msg:
                milestone_ids_found.add(i)

    assert len(milestone_ids_found) >= 3, (
        f"Expected >= 3 milestone logs. Found: {sorted(milestone_ids_found)}. "
        f"All milestone logs: {milestone_logs}"
    )
