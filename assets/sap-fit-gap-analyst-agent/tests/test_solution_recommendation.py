"""Test: agent produces at least one recommendation for each Gap requirement."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest


@pytest.mark.asyncio
async def test_solution_categories_in_prompt():
    """System prompt must include all 5 solution categories."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    for category in ["SAP Product", "BTP Extension (CAP)", "SAP Build Template",
                     "n8n Workflow", "AI Agent"]:
        assert category in prompt, f"Category '{category}' missing from system prompt"


@pytest.mark.asyncio
async def test_sap_suite_domains_constant():
    """SAP_SUITE_DOMAINS must cover all 7 expected product domains."""
    from agent import SAP_SUITE_DOMAINS
    expected = ["S4HANA", "SuccessFactors", "Ariba", "BTP", "Concur", "IBP", "AnalyticsCloud"]
    for domain in expected:
        assert domain in SAP_SUITE_DOMAINS, f"Domain '{domain}' missing"


@pytest.mark.asyncio
async def test_s4hana_modules_in_prompt():
    """System prompt must reference key S/4HANA modules."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    for module in ["FI", "MM", "SD", "PP"]:
        assert module in prompt, f"S/4HANA module '{module}' missing from prompt"


@pytest.mark.asyncio
async def test_successfactors_in_prompt():
    """System prompt must reference SuccessFactors modules."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "SuccessFactors" in prompt
    assert "Employee Central" in prompt


@pytest.mark.asyncio
async def test_ariba_in_prompt():
    """System prompt must reference SAP Ariba capabilities."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "Ariba" in prompt
    assert "Sourcing" in prompt


@pytest.mark.asyncio
async def test_guardrail_no_fabrication_in_prompt():
    """System prompt must include the no-fabrication guardrail."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "Never fabricate" in prompt or "never fabricate" in prompt.lower()


@pytest.mark.asyncio
async def test_m4_log_achieved(mock_mcp_tools, caplog):
    """M4.achieved must be logged when recommendation content present."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.INFO, logger="agent"):
        await agent._log_solution_recommendation(
            "For this gap we recommend a BTP Extension (CAP) using SAP BTP Integration Suite."
        )
    assert any("M4.achieved" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_m4_log_missed(mock_mcp_tools, caplog):
    """M4.missed must be logged when no recommendation content present."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.WARNING, logger="agent"):
        await agent._log_solution_recommendation("Here is a summary of requirements.")
    assert any("M4.missed" in r.message for r in caplog.records)
