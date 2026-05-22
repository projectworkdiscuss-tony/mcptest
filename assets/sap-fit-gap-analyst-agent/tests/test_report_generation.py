"""Test: Markdown report output contains all 7 required sections."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest


MOCK_REPORT = """
## Executive Summary
- 3 requirements analyzed; 2 Fit, 1 Gap
- S/4HANA covers procurement standard processes
- Custom BTP Extension recommended for approval workflow gap

## Business Architecture (RBA)
Source to Pay (E2E-216)
└── Procurement Execution
    └── Purchase Requisition Management
    └── Purchase Order Management

## Customer Landscape Context
- SAP S/4HANA On Premise (active, functionally perfect) — covers procurement
- SAP Ariba Procurement (active) — covers sourcing

## Fit-Gap Analysis Table
| Requirement | Classification | Standard SAP Asset | API/MCP ORD ID | Gap? | Recommendation |
|---|---|---|---|---|---|
| Purchase Requisition | Fit | SAP S/4HANA MM | — | No | Configure ME51N |
| Multi-level approval | Gap | — | — | Yes | BTP Extension (CAP) |

## Solution Recommendations
### Gap: Multi-level approval workflow
**Category:** BTP Extension (CAP)
**Product:** SAP BTP, CAP Node.js + SAP Build Work Zone

## Fast Track Implementation Approach
1. Configure S/4HANA MM (Low effort)
2. Build CAP approval workflow (High effort)
3. Deploy to SAP BTP (Medium effort)

## Next Steps
1. Confirm S/4HANA system landscape with customer
2. Schedule BTP Extension scoping workshop
3. Review SAP Build Process Automation as alternative
"""


@pytest.mark.asyncio
async def test_report_sections_constant():
    """REPORT_SECTIONS must contain all 7 required sections."""
    from agent import REPORT_SECTIONS
    assert len(REPORT_SECTIONS) == 7
    expected = [
        "Executive Summary", "Business Architecture", "Customer Landscape Context",
        "Fit-Gap Table", "Solution Recommendations", "Fast Track Implementation", "Next Steps"
    ]
    for section in expected:
        assert section in REPORT_SECTIONS, f"'{section}' missing from REPORT_SECTIONS"


@pytest.mark.asyncio
async def test_m5_log_achieved_with_full_report(mock_mcp_tools, caplog):
    """M5.achieved must be logged when report contains >= 5 required sections."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.INFO, logger="agent"):
        await agent._log_report_generation(MOCK_REPORT)
    assert any("M5.achieved" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_m5_log_missed_with_incomplete_report(mock_mcp_tools, caplog):
    """M5.missed must be logged when report is missing most sections."""
    import logging
    from agent import SampleAgent
    agent = SampleAgent()
    agent._tools = mock_mcp_tools
    with caplog.at_level(logging.WARNING, logger="agent"):
        await agent._log_report_generation("Here is a brief summary of the analysis.")
    assert any("M5.missed" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_report_sections_in_prompt():
    """System prompt must reference all 7 report sections."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    for section in ["Executive Summary", "Business Architecture", "Fit-Gap", "Recommendation",
                    "Fast Track", "Next Steps", "Landscape"]:
        assert section in prompt, f"Section '{section}' missing from system prompt"


@pytest.mark.asyncio
async def test_report_table_format_in_prompt():
    """System prompt must define the Fit-Gap table column structure."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "Requirement" in prompt
    assert "Classification" in prompt
    assert "Gap?" in prompt
    assert "Recommendation" in prompt


@pytest.mark.asyncio
async def test_qa_mode_constant():
    """QA_MODE_ACTIVE_AFTER_REPORT must be True."""
    from agent import QA_MODE_ACTIVE_AFTER_REPORT
    assert QA_MODE_ACTIVE_AFTER_REPORT is True


@pytest.mark.asyncio
async def test_qa_mode_in_prompt():
    """System prompt must instruct agent to enter Q&A mode after report generation."""
    from agent import get_system_prompt
    prompt = get_system_prompt()
    assert "Q&A" in prompt or "follow-up" in prompt.lower()
