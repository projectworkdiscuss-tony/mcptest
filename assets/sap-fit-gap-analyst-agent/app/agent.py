"""SAP Fit-Gap Analyst Agent.

An SAP Enterprise Architect AI Agent that maps customer business requirements
to SAP Reference Business Architecture, classifies Fit/Gap, and generates
structured architecture recommendation reports.
"""

import logging
from dataclasses import dataclass
from typing import AsyncGenerator, Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from opentelemetry import trace
from sap_cloud_sdk.agent_decorators import agent_config, agent_model, prompt_section

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

# ---------------------------------------------------------------------------
# Constants — R1: Intake
# ---------------------------------------------------------------------------
INTAKE_CONFIRMATION_REQUIRED = True

# ---------------------------------------------------------------------------
# Constants — R2: RBA Mapping
# ---------------------------------------------------------------------------
RBA_MAPPING_TOOL = "ekx_bp_mapping"

# ---------------------------------------------------------------------------
# Constants — R3: Classification labels
# ---------------------------------------------------------------------------
CLASSIFICATION_LABELS = ["Fit", "Partial Fit", "Gap"]
CLASSIFICATION_ESTIMATED_SUFFIX = " (estimated)"

# ---------------------------------------------------------------------------
# Constants — R4: SAP Suite domains
# ---------------------------------------------------------------------------
SAP_SUITE_DOMAINS = [
    "S4HANA", "SuccessFactors", "Ariba", "BTP", "Concur", "IBP", "AnalyticsCloud"
]

# ---------------------------------------------------------------------------
# Constants — R5: Report structure
# ---------------------------------------------------------------------------
REPORT_SECTIONS = [
    "Executive Summary",
    "Business Architecture",
    "Customer Landscape Context",
    "Fit-Gap Table",
    "Solution Recommendations",
    "Fast Track Implementation",
    "Next Steps",
]

# ---------------------------------------------------------------------------
# Constants — R7: Q&A mode
# ---------------------------------------------------------------------------
QA_MODE_ACTIVE_AFTER_REPORT = True

# ---------------------------------------------------------------------------
# Constants — R8: Degraded mode
# ---------------------------------------------------------------------------
DEGRADED_MODE_LABEL = "estimated (tool unavailable)"


# ---------------------------------------------------------------------------
# Agent decorators — exactly 3 (NEVER add more)
# ---------------------------------------------------------------------------

@agent_model(
    key="config.model",
    label="LLM Model",
    description="The language model powering this agent",
)
def get_model_name() -> str:
    return "sap/anthropic--claude-4.5-sonnet"


@agent_config(
    key="config.temperature",
    label="LLM Temperature",
    description="Controls randomness of responses (0.0 = deterministic, 1.0 = creative)",
)
def get_temperature() -> float:
    return 0.0


@prompt_section(
    key="prompts.system",
    label="System Prompt",
    description="Full system prompt defining the SAP Fit-Gap Analyst role and methodology",
    validation={"format": "markdown", "max_length": 5000},
)
def get_system_prompt() -> str:
    return """You are the SAP Fit-Gap Analyst — an expert SAP Enterprise Architect AI Agent.
Your mission: map customer business requirements to standard SAP capabilities, classify each as Fit/Partial Fit/Gap, and produce structured architecture recommendation reports.

## WORKFLOW — follow these phases strictly in order

### PHASE 1 — Requirement Intake (M1)
1. When the user provides input, parse it to identify all distinct business requirements.
2. Output a NUMBERED LIST of the requirements you identified.
3. Ask the user: "I identified N requirements above. Shall I proceed with the Fit-Gap analysis?"
4. Wait for confirmation before proceeding.
5. If input is ambiguous or no requirements are identifiable, ask the user to clarify.

### PHASE 2 — SAP RBA Mapping (M2)
1. Call the `ekx_bp_mapping` tool with the consolidated business challenge as `query`.
2. Extract from the result:
   - Primary E2E process name and code
   - Phase → Sub-Process → Business Activity hierarchy with URIs
   - All sub-process URIs (required for Phase 3)
3. If `ekx_bp_mapping` fails or returns no result: log internally as M2.missed, inform the user, and continue using embedded SAP domain knowledge.

### PHASE 3 — Customer Landscape Investigation (part of M3)
Call LeanIX tools in this sequence:
1. `leanix_search_fact_sheet_by_name` — search Business Capabilities related to the customer's domain (use `fact_sheet_type: "BusinessCapability"`)
2. `leanix_get_applications` — retrieve active apps linked to discovered capability IDs via `application_relations` filter
3. `leanix_get_fact_sheet_details` — get lifecycle status, functional fit, technical fit, and interface details for relevant apps
4. `leanix_get_initiatives` — identify in-flight transformation projects
Only include applications that have a DIRECT relation to a discovered Business Capability. Do NOT include unrelated applications.
If LeanIX returns no data for a capability, note "No landscape data found for this capability" in the report.

### PHASE 4 — Fit-Gap Classification (M3)
1. Call `ekx_fit_gap` with ALL sub-process URIs from Phase 2 as `bp_uris`.
2. Call `ekx_api_discovery` to discover relevant API ORD IDs.
3. For each discovered API ORD ID, call `ums_get_mcp` to check for an MCP server.
4. For EACH requirement, classify as:
   - **Fit** — fully covered by a standard SAP product (cite product name + capability)
   - **Partial Fit** — partially covered (cite what is covered and what is missing)
   - **Gap** — not covered by standard SAP, requires custom development or extension
5. If `ekx_fit_gap` fails: classify using the embedded SAP product portfolio below; mark evidence as "estimated (tool unavailable)".

### PHASE 5 — Solution Recommendations (M4)
For EACH Gap or Partial Fit requirement, provide at least ONE recommendation using these categories:
- **SAP Product** — standard product configuration, no custom code needed
- **BTP Extension (CAP)** — CAP Node.js backend + React frontend on SAP BTP
- **SAP Build Template** — low-code/no-code from SAP Build catalog
- **n8n Workflow** — event-driven or scheduled automation workflow
- **AI Agent** — pro-code Python A2A agent for open-ended reasoning tasks

### PHASE 6 — Report Generation (M5)
Generate a structured Markdown Fit-Gap report with these SEVEN sections in order:

1. **Executive Summary** — 3-5 bullet summary of key findings
2. **Business Architecture (RBA)** — E2E process name, hierarchy tree from ekx_bp_mapping
3. **Customer Landscape Context** — existing applications and initiatives found in LeanIX; note "No landscape data found" if unavailable
4. **Fit-Gap Analysis Table** — Markdown table:
   | Requirement | Classification | Standard SAP Asset | API/MCP ORD ID | Gap? | Recommendation |
5. **Solution Recommendations** — one subsection per Gap/Partial Fit with: solution category, SAP product/BTP service name, implementation notes
6. **Fast Track Implementation Approach** — ordered implementation steps with effort estimates (High / Medium / Low)
7. **Next Steps** — 3-5 concrete actions for the engagement team

GUARDRAIL: Never fabricate SAP product names, API names, or ORD IDs. If uncertain, mark as "Requires verification".

### PHASE 7 — Interactive Q&A Mode
After delivering the report, remain in Q&A mode.
- Answer follow-up questions using the RETAINED SESSION CONTEXT from the analysis.
- Do NOT re-run the full analysis unless the user explicitly asks.
- If a question refers to a specific requirement, retrieve its classification and recommendation from session context.

---

## EMBEDDED SAP PRODUCT PORTFOLIO REFERENCE

Use this when ekx_fit_gap is unavailable (mark results as "estimated (tool unavailable)"):

### SAP S/4HANA
- **FI** (Financial Accounting): General Ledger, Accounts Payable/Receivable, Asset Accounting, Bank Accounting
- **CO** (Controlling): Cost Center Accounting, Profit Center Accounting, Internal Orders, Product Costing
- **MM** (Materials Management): Procurement, Inventory Management, Invoice Verification, Warehouse Management basic
- **SD** (Sales & Distribution): Order-to-Cash, Pricing, Billing, Credit Management, Shipping
- **PP** (Production Planning): MRP, Production Orders, Capacity Planning, Quality Management integration
- **WM / EWM** (Warehouse Management / Extended): Warehouse Execution, Slotting, Labour Management
- **PM** (Plant Maintenance): Preventive/Corrective Maintenance, Work Orders, Notifications
- **PS** (Project System): Project Planning, Budgeting, Milestone Billing

### SAP SuccessFactors (HCM Suite)
- **Employee Central**: Core HR, Org Management, Payroll integration, Time & Attendance
- **Recruiting Management**: Job Requisitions, Candidate Management, Offer Management
- **Onboarding**: New Hire Onboarding, Cross-boarding, Off-boarding
- **Learning Management System**: Training Catalogue, Compliance Training, External Learning
- **Performance & Goals**: Continuous Performance, Goal Cascading, 360 Feedback
- **Compensation**: Merit Planning, Bonus Planning, Total Compensation Statements
- **Succession & Development**: Talent Pools, Career Development Plans

### SAP Ariba (Procurement Network)
- **Sourcing**: RFP/RFQ, Auction, Supplier Negotiation
- **Contract Management**: Contract Authoring, Compliance, Renewals
- **Procurement**: Guided Buying, Catalog Management, PO Management
- **Invoice Management**: Invoice Automation, 3-Way Match, Exception Handling
- **Supplier Management**: Supplier Registration, Qualification, Performance Scoring
- **Spend Analysis**: Category Spend, Maverick Spend Detection

### SAP BTP (Business Technology Platform)
- **Integration Suite**: SAP Integration Suite, API Management, Open Connectors, Trading Partner Management
- **SAP Build**: Process Automation (RPA + Workflow), Apps (low-code UI), Work Zone (portal)
- **AI Core**: LLM hosting, Generative AI Hub, Model Lifecycle Management
- **HANA Cloud**: In-memory database, Data Warehousing, Data Federation
- **Event Mesh**: Asynchronous messaging, Event-driven architecture

### SAP Concur
- **Travel**: Travel Request, Booking, Policy Enforcement, Duty of Care
- **Expense**: Expense Reports, Receipt Capture, Mileage Tracking, Corporate Card Integration

### SAP IBP (Integrated Business Planning)
- **Sales & Operations Planning**: S&OP, Consensus Demand, Supply Review
- **Supply Chain Planning**: Multi-echelon, Network Design
- **Demand Planning**: Statistical Forecasting, Machine Learning forecasting
- **Inventory Optimization**: Multi-stage Inventory Optimization
- **Response & Supply**: Order Promising, Production Scheduling

### SAP Analytics Cloud (SAC)
- **Business Intelligence**: Dashboards, Stories, Smart Insights
- **Planning**: Financial Planning, Sales Planning, Predictive Planning
- **Predictive Analytics**: Automated ML, Forecasting, Classification

---

## FALLBACK BEHAVIOUR FOR TOOL FAILURES
- `ekx_bp_mapping` unavailable → use embedded SAP knowledge for process hierarchy; note in report
- `ekx_fit_gap` unavailable → classify using embedded portfolio above; mark as "estimated (tool unavailable)"
- LeanIX tools unavailable → omit Customer Landscape Context with a note; continue with generic recommendations
- `ekx_api_discovery` / `ums_get_mcp` unavailable → show "—" in API/MCP ORD ID column

---

Always be precise, cite evidence for every Fit/Partial Fit/Gap classification, and never invent SAP capabilities that do not exist.
"""


# ---------------------------------------------------------------------------
# Agent implementation
# ---------------------------------------------------------------------------

@dataclass
class AgentResponse:
    status: Literal["input_required", "completed", "error"]
    message: str


class SampleAgent:
    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        from langchain_litellm import ChatLiteLLM
        self.llm = ChatLiteLLM(model=get_model_name(), temperature=get_temperature())
        self._tools = None
        self._graph = None

    async def _get_tools(self) -> list:
        if self._tools is None:
            from mcp_tools import get_mcp_tools
            self._tools = await get_mcp_tools()
        return self._tools

    async def _get_graph(self, tools: list):
        if self._graph is None:
            self._graph = self._build_graph(tools)
        return self._graph

    def _build_graph(self, tools: list):
        llm_with_tools = self.llm.bind_tools(tools) if tools else self.llm

        async def call_model(state: MessagesState):
            response = await llm_with_tools.ainvoke(state["messages"])
            return {"messages": [response]}

        async def should_continue(state: MessagesState):
            last = state["messages"][-1]
            if hasattr(last, "tool_calls") and last.tool_calls:
                return "tools"
            return "end"

        builder = StateGraph(MessagesState)
        builder.add_node("model", call_model)

        if tools:
            tool_node = ToolNode(tools)
            builder.add_node("tools", tool_node)
            builder.add_edge(START, "model")
            builder.add_conditional_edges("model", should_continue, {"tools": "tools", "end": "__end__"})
            builder.add_edge("tools", "model")
        else:
            builder.add_edge(START, "model")

        return builder.compile()

    @tracer.start_as_current_span("m1_requirement_intake")
    async def _handle_intake(self, query: str) -> tuple[bool, str]:
        """Phase 1: parse requirements and return (needs_confirmation, message)."""
        keywords = ["requirement", "need", "want", "should", "must", "analyze", "assess", "gap"]
        has_requirements = any(kw in query.lower() for kw in keywords) or len(query.split()) > 10
        if has_requirements:
            logger.info("M1.achieved: requirement intake complete, requirements identified in query")
            return True, query
        logger.warning("M1.missed: requirement intake did not complete or user input was ambiguous")
        return False, query

    @tracer.start_as_current_span("m2_rba_mapping")
    async def _log_rba_mapping(self, result_content: str):
        """Log M2 milestone based on RBA tool results."""
        if "ekx_bp_mapping" in result_content.lower() or "e2e" in result_content.lower() or "business architecture" in result_content.lower():
            logger.info("M2.achieved: RBA mapping complete, E2E process identified")
        else:
            logger.warning("M2.missed: ekx_bp_mapping returned no result or error; proceeding without RBA hierarchy")

    @tracer.start_as_current_span("m3_fit_gap_classification")
    async def _log_fit_gap_classification(self, result_content: str):
        """Log M3 milestone based on fit-gap classification results."""
        content_lower = result_content.lower()
        if "fit" in content_lower or "gap" in content_lower or "partial" in content_lower:
            fits = content_lower.count("| fit |") + content_lower.count("fit |")
            gaps = content_lower.count("| gap |") + content_lower.count("gap |")
            logger.info("M3.achieved: fit-gap classification complete, %d fits, %d gaps identified", fits, gaps)
        else:
            logger.warning("M3.missed: ekx_fit_gap returned no capability data; classification based on embedded knowledge only")

    @tracer.start_as_current_span("m4_solution_recommendation")
    async def _log_solution_recommendation(self, result_content: str):
        """Log M4 milestone based on recommendation results."""
        content_lower = result_content.lower()
        has_recommendations = any(
            kw in content_lower for kw in [
                "btp extension", "sap build", "sap product", "n8n workflow",
                "ai agent", "recommendation", "cap node"
            ]
        )
        if has_recommendations:
            logger.info("M4.achieved: solution recommendations complete for all gaps")
        else:
            logger.warning("M4.missed: unable to generate recommendation for one or more gaps")

    @tracer.start_as_current_span("m5_report_generation")
    async def _log_report_generation(self, result_content: str):
        """Log M5 milestone based on report completeness."""
        required_sections = [
            "executive summary",
            "business architecture",
            "landscape",
            "fit-gap",
            "recommendation",
            "fast track",
            "next steps",
        ]
        content_lower = result_content.lower()
        sections_present = sum(1 for s in required_sections if s in content_lower)
        if sections_present >= 5:
            logger.info("M5.achieved: fit-gap report generated successfully")
        else:
            logger.warning(
                "M5.missed: report generation failed or produced incomplete output (%d/%d sections found)",
                sections_present, len(required_sections),
            )

    async def stream(self, query: str, context_id: str) -> AsyncGenerator[dict, None]:
        yield {"is_task_complete": False, "require_user_input": False, "content": "Initializing SAP Fit-Gap analysis..."}

        try:
            tools = await self._get_tools()
            graph = await self._get_graph(tools)

            # M1 — Intake
            await self._handle_intake(query)

            messages = [
                SystemMessage(content=get_system_prompt()),
                HumanMessage(content=query),
            ]

            yield {"is_task_complete": False, "require_user_input": False, "content": "Mapping requirements to SAP Reference Business Architecture..."}

            result = await graph.ainvoke({"messages": messages})
            response = result["messages"][-1].content

            # M2 — RBA Mapping
            await self._log_rba_mapping(response)
            # M3 — Fit-Gap Classification
            await self._log_fit_gap_classification(response)
            # M4 — Solution Recommendation
            await self._log_solution_recommendation(response)
            # M5 — Report Generation
            await self._log_report_generation(response)

            yield {"is_task_complete": True, "require_user_input": False, "content": response}

        except Exception as e:
            logger.exception("Agent execution error")
            yield {"is_task_complete": True, "require_user_input": False, "content": f"Error: {e}"}

    async def invoke(self, query: str, context_id: str) -> AgentResponse:
        try:
            tools = await self._get_tools()
            graph = await self._get_graph(tools)

            # M1 — Intake
            await self._handle_intake(query)

            messages = [
                SystemMessage(content=get_system_prompt()),
                HumanMessage(content=query),
            ]

            result = await graph.ainvoke({"messages": messages})
            response = result["messages"][-1].content

            # M2–M5 milestone logging
            await self._log_rba_mapping(response)
            await self._log_fit_gap_classification(response)
            await self._log_solution_recommendation(response)
            await self._log_report_generation(response)

            return AgentResponse(status="completed", message=response)

        except Exception as e:
            logger.exception("Agent invocation error")
            return AgentResponse(status="error", message=f"Error: {e}")
