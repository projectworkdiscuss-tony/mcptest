# Specification: sap-fit-gap-analyst-agent

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent.md](../guidelines-agent.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [ ] Read `product-requirements-document.md` and `intent.md` to understand the full agent scope before writing any code
- [ ] Bootstrap agent code in `assets/sap-fit-gap-analyst-agent/` using skill `sap-agent-bootstrap` (invoke from inside `assets/sap-fit-gap-analyst-agent/`, use copy commands — do NOT create files manually)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

## R1 — Business Requirement Intake

- [ ] In `app/agent.py`, implement the `@prompt_section` system prompt with a structured **intake protocol**:
  - The agent MUST parse free-text or structured customer business requirements as its first interaction step
  - After parsing, the agent MUST output a numbered list of identified requirements and ask the user to confirm before proceeding with analysis
  - If input is ambiguous or no requirements are identifiable, the agent MUST ask the user to clarify
- [ ] Add plain Python constant `INTAKE_CONFIRMATION_REQUIRED = True` to enforce confirmation step before analysis
- [ ] Implement intake logic in `app/agent.py` so the agent returns a confirmation summary (e.g., "I identified N requirements. Shall I proceed with the Fit-Gap analysis?")

## R2 — SAP RBA Mapping (ekx_bp_mapping)

- [ ] Wire `ekx_bp_mapping` tool from MCP via `get_mcp_tools()` in `mcp_tools.py` (already scaffolded by bootstrap — do NOT add new decorated functions)
- [ ] In the system prompt (`@prompt_section`), instruct the agent to call `ekx_bp_mapping` with the consolidated customer business challenge as `query` for every new analysis session
- [ ] Instruct the agent in the system prompt to extract from the `ekx_bp_mapping` result:
  - Primary E2E process name and code
  - Phase → Sub-Process → Business Activity hierarchy
  - Sub-process URIs (needed for `ekx_fit_gap` in the next step)
- [ ] Instruct the agent to gracefully degrade if `ekx_bp_mapping` returns an error: log `M2.missed`, inform the user, and continue with LeanIX + embedded knowledge
- [ ] Add plain Python constant `RBA_MAPPING_TOOL = "ekx_bp_mapping"` for documentation clarity

## R3 — Fit-Gap Classification (ekx_fit_gap + LeanIX)

- [ ] Wire `ekx_fit_gap` tool from MCP via `get_mcp_tools()`
- [ ] Wire LeanIX tools from MCP via `get_mcp_tools()`: `leanix_search_fact_sheet_by_name`, `leanix_get_applications`, `leanix_get_fact_sheet_details`, `leanix_get_initiatives`
- [ ] Wire EKX discovery tools from MCP via `get_mcp_tools()`: `ekx_api_discovery`, `ums_get_mcp`
- [ ] In the system prompt, instruct the agent to:
  1. Call `ekx_fit_gap` with all sub-process URIs from the RBA mapping result as `bp_uris`
  2. Call LeanIX tools to discover existing customer applications relevant to the requirements
  3. For each requirement, classify as **Fit** (covered by standard SAP), **Partial Fit** (partially covered), or **Gap** (requires customization/extension), with the supporting SAP product name and capability as evidence
  4. Mark evidence as "estimated (tool unavailable)" if `ekx_fit_gap` failed
- [ ] Add plain Python constants:
  ```python
  CLASSIFICATION_LABELS = ["Fit", "Partial Fit", "Gap"]
  CLASSIFICATION_ESTIMATED_SUFFIX = " (estimated)"
  ```

## R4 — Solution Recommendation Engine

- [ ] In the system prompt (`@prompt_section`), embed the full **SAP Solution Category reference** covering all valid recommendation types:
  - `SAP Product` — configuration only, no custom code
  - `BTP Extension (CAP)` — CAP Node.js backend + React frontend on BTP
  - `SAP Build Template` — low-code/no-code from SAP Build catalog
  - `n8n Workflow` — event-driven or scheduled automation
  - `AI Agent` — pro-code Python A2A agent for open-ended reasoning
- [ ] In the system prompt, instruct the agent: for each **Gap** or **Partial Fit** requirement, recommend at least one solution category with the specific SAP product, BTP service, or custom component name
- [ ] In the system prompt, embed the **SAP product portfolio reference** covering:
  - **S/4HANA**: FI (Financial Accounting), CO (Controlling), MM (Materials Management), SD (Sales & Distribution), PP (Production Planning), WM (Warehouse Management), PM (Plant Maintenance), PS (Project System)
  - **SuccessFactors**: HCM suite (Employee Central, Recruiting, Learning, Compensation, Performance & Goals)
  - **Ariba**: Procurement Network, Sourcing, Contracts, Invoice Management, Supplier Management
  - **SAP BTP**: Integration Suite, API Management, SAP Build (Process Automation, Apps, Work Zone), AI Core, HANA Cloud, Event Mesh
  - **SAP Concur**: Travel & Expense management
  - **SAP IBP**: Integrated Business Planning (Sales & Operations, Supply Chain, Demand, Inventory, Response)
  - **SAP Analytics Cloud**: BI, Planning, Predictive
- [ ] Add plain Python constant `SAP_SUITE_DOMAINS = ["S4HANA", "SuccessFactors", "Ariba", "BTP", "Concur", "IBP", "AnalyticsCloud"]`

## R5 — Structured Fit-Gap Report Generation

- [ ] In the system prompt, instruct the agent to generate a structured Markdown Fit-Gap report at the end of the analysis workflow. The report MUST contain the following sections in order:
  1. **Executive Summary** — 3–5 bullet summary of key findings
  2. **Business Architecture (RBA)** — E2E process name, hierarchy tree (from `ekx_bp_mapping`)
  3. **Customer Landscape Context** — relevant existing applications found in LeanIX
  4. **Fit-Gap Analysis Table** — Markdown table with columns: `Requirement | Classification | Standard SAP Asset | API/MCP ORD ID | Gap? | Recommendation`
  5. **Solution Recommendations** — one section per Gap/Partial Fit with recommended solution category, SAP product/service name, and implementation notes
  6. **Fast Track Implementation Approach** — ordered list of implementation steps with effort estimates (High/Medium/Low)
  7. **Next Steps** — 3–5 concrete next actions for the engagement team
- [ ] In the system prompt, add guardrail: "Never fabricate SAP product names, API names, or ORD IDs. If uncertain, mark as 'Requires verification'."
- [ ] Add plain Python constant `REPORT_SECTIONS = ["Executive Summary", "Business Architecture", "Customer Landscape Context", "Fit-Gap Table", "Solution Recommendations", "Fast Track Implementation", "Next Steps"]`

## R6 — Customer Landscape Integration (LeanIX)

- [ ] In the system prompt, instruct the agent to call LeanIX tools in the following sequence for each analysis:
  1. `leanix_search_fact_sheet_by_name` — search for Business Capabilities related to the customer's domain
  2. `leanix_get_applications` with `application_relations` filter on discovered capability IDs — retrieve active applications
  3. `leanix_get_fact_sheet_details` — retrieve lifecycle status, technical fit, functional fit, and interface details for relevant apps
  4. `leanix_get_initiatives` — identify in-flight transformation projects linked to the relevant capabilities
- [ ] In the system prompt, instruct the agent: if LeanIX returns no data for a capability, note "No landscape data found for this capability" in the Customer Landscape Context section
- [ ] In the system prompt, add guardrail: include only LeanIX applications that have a direct relation to a discovered Business Capability — do NOT include unrelated applications

## R7 — Interactive Q&A Mode

- [ ] Implement conversation state management in `app/agent.py` so the agent retains context across turns within a session (standard LangGraph/LangChain state — do NOT use external storage)
- [ ] In the system prompt, instruct the agent: after report generation, remain in Q&A mode where follow-up questions about any requirement, classification, or recommendation are answered using the retained session context
- [ ] In the system prompt, add instruction: "If a follow-up question refers to a previously analyzed requirement, retrieve its classification and recommendation from the current session context. Do not re-run the full analysis unless explicitly asked."
- [ ] Add plain Python constant `QA_MODE_ACTIVE_AFTER_REPORT = True`

## R8 — Graceful Degradation for Tool Failures

- [ ] In the system prompt, define explicit fallback behaviour for each tool failure scenario:
  - `ekx_bp_mapping` unavailable → use embedded SAP domain knowledge for process hierarchy; emit `M2.missed` log
  - `ekx_fit_gap` unavailable → classify using embedded SAP product portfolio reference; mark evidence as "estimated"; emit `M3.missed` log
  - LeanIX tools unavailable → omit Customer Landscape Context section with a note; continue with generic recommendations
  - `ekx_api_discovery` / `ums_get_mcp` unavailable → leave API/MCP ORD ID column as "—"
- [ ] Add plain Python constant `DEGRADED_MODE_LABEL = "estimated (tool unavailable)"`

## Instrumentation — Business Step Milestones

- [ ] Implement OpenTelemetry spans and structured log statements for all 5 milestones in `app/agent.py`. Use `@tracer.start_as_current_span` for each business step wrapper:

  **M1 — Requirement Intake**
  ```python
  logger.info("M1.achieved: requirement intake complete, %d requirements identified", n)
  logger.warning("M1.missed: requirement intake did not complete or user input was ambiguous")
  ```

  **M2 — RBA Mapping**
  ```python
  logger.info("M2.achieved: RBA mapping complete, E2E process identified as %s", e2e_name)
  logger.warning("M2.missed: ekx_bp_mapping returned no result or error; proceeding without RBA hierarchy")
  ```

  **M3 — Fit-Gap Classification**
  ```python
  logger.info("M3.achieved: fit-gap classification complete, %d fits, %d gaps identified", fits, gaps)
  logger.warning("M3.missed: ekx_fit_gap returned no capability data; classification based on embedded knowledge only")
  ```

  **M4 — Solution Recommendation**
  ```python
  logger.info("M4.achieved: solution recommendations complete for all %d gaps", n_gaps)
  logger.warning("M4.missed: unable to generate recommendation for one or more gaps")
  ```

  **M5 — Report Generation**
  ```python
  logger.info("M5.achieved: fit-gap report generated successfully")
  logger.warning("M5.missed: report generation failed or produced incomplete output")
  ```

- [ ] Verify `auto_instrument()` is called at the top of `main.py` before any AI framework imports

## MCP Mock Configuration

- [ ] Generate `mcp-mock.json` using the `mcp-mock-config` skill. The mock must include representative responses for all tools:
  - `ekx_bp_mapping`: mock result with an E2E process, 2 phases, 3 sub-processes with URIs
  - `ekx_fit_gap`: mock result with 2 products, each with 2–3 capabilities (mandatory + optional)
  - `leanix_search_fact_sheet_by_name`: mock Business Capability fact sheet result
  - `leanix_get_applications`: mock list of 2 applications with lifecycle status
  - `leanix_get_fact_sheet_details`: mock application details with functional/technical fit
  - `leanix_get_initiatives`: mock initiative linked to a capability
  - `ekx_api_discovery`: mock API ORD ID result with 1 API entry
  - `ums_get_mcp`: mock MCP server ORD ID resolution result

## Testing

- [ ] `conftest.py` only sets `IBD_TEST=true` — this causes the agent to run with mock MCP tool results during tests
- [ ] Write unit tests in `assets/sap-fit-gap-analyst-agent/tests/` — exactly one per tool, run each immediately after writing. Required tool tests:
  - `test_ekx_bp_mapping.py` — verifies agent calls `ekx_bp_mapping` and extracts E2E process + sub-process URIs
  - `test_ekx_fit_gap.py` — verifies agent calls `ekx_fit_gap` with sub-process URIs and classifies requirements
  - `test_leanix_tools.py` — verifies agent calls LeanIX tools and includes landscape context in output
  - `test_solution_recommendation.py` — verifies agent produces at least one recommendation for each Gap requirement
  - `test_report_generation.py` — verifies Markdown report output contains all 7 required sections
  - `test_graceful_degradation.py` — verifies agent produces a valid output when `ekx_bp_mapping` and `ekx_fit_gap` return errors
- [ ] Write one integration test `tests/test_integration.py` executing end-to-end agent flow with real LLM: submit a sample set of business requirements and verify the agent produces a complete Fit-Gap report with all required sections
- [ ] Run `pytest` from `assets/sap-fit-gap-analyst-agent/` (no args) — if coverage < 70%, add tests until threshold met
- [ ] Verify `assets/sap-fit-gap-analyst-agent/app/agent.py` has exactly 3 decorated functions: run `grep -c "^@agent_model\|^@agent_config\|^@prompt_section" assets/sap-fit-gap-analyst-agent/app/agent.py` and confirm it returns 3
- [ ] Run `pytest` again from `assets/sap-fit-gap-analyst-agent/` (no args) to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/sap-fit-gap-analyst-agent/` — if not, run pytest again until it does
