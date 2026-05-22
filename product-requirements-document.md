# Product Requirements Document (PRD)

**Title:** SAP Enterprise Architect AI Agent — Fit-Gap Analyst  
**Date:** 2026-04-28  
**Owner:** SAP Enterprise Architecture Practice  
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**  
Enterprise architects and SAP solution consultants spend days manually mapping customer requirements to SAP capabilities, producing inconsistent results with no repeatable methodology. This AI agent automates the full fit-gap workflow — from requirement intake to structured architecture recommendation reports — in minutes, not days.

**Business Need:**  
There is no standard SAP tool that automates the fit-gap analysis process across the full SAP product suite. The analysis currently depends on individual consultant knowledge and is bottlenecked by experience gaps, time pressure, and inconsistent documentation. The Enterprise Architecture Management capability exists in the customer landscape (LeanIX BC683) but has no application linked to it — confirming this is an unmet capability gap.

**Expected Value:**  
- Reduce fit-gap analysis cycle time from days to under 30 minutes per engagement  
- Standardize output quality across architect seniority levels  
- Increase reuse of standard SAP best practices by surfacing existing SAP product coverage automatically

**Product Objectives (Prioritized):**
1. Accurately classify each customer requirement as Fit, Partial Fit, or Gap using SAP RBA and product knowledge
2. Generate a complete, structured Markdown Fit-Gap report with architecture recommendations and implementation approach
3. Support interactive Q&A so architects can drill into findings without re-running the full analysis
4. Cover the full SAP Suite: S/4HANA (FI, MM, SD, PP, WM), SuccessFactors, Ariba, BTP, SAP Build, Concur, IBP

---

## User Profiles & Personas

### Primary Persona: The SAP Solution Architect

Marcus is a 38-year-old SAP solution architect at a large SI. He runs 3–5 customer fit-gap workshops per month across different industries and SAP domains. He spends 2–3 days per engagement manually mapping requirements to SAP capabilities and writing recommendation reports. He has deep S/4HANA knowledge but limited breadth in newer products like SAP Build, IBP, and SuccessFactors. He often misses recommending relevant SAP standard capabilities because he doesn't have time to review every product's release notes. He needs a reliable knowledge partner that extends his coverage and dramatically speeds up report generation.

### Secondary Persona: The Enterprise Architect (Customer-Side)

Anika is a 44-year-old Chief Enterprise Architect at a manufacturing company planning an S/4HANA transformation. She attends fit-gap workshops as a stakeholder and needs the outputs to feed her architecture decision records. She values traceability — every recommendation must link back to a stated requirement — and needs reports she can share with her CTO without embarrassment. She is skeptical of AI-generated content unless it clearly cites the knowledge source.

### Other User Types

- **Delivery Manager**: Uses the report to scope extensions and estimate build effort
- **Business Analyst**: Uses gap findings to write user stories for custom development
- **SAP Pre-Sales Consultant**: Uses fit recommendations to accelerate RFP responses

---

## Goals and Non-Goals

### Goals (In Scope)

- Accept customer business requirements as free-text or structured input
- Map requirements to SAP Reference Business Architecture (E2E process → phase → sub-process → business activity) using `ekx_bp_mapping`
- Identify standard SAP product capabilities that cover each requirement using `ekx_fit_gap`
- Query the customer's enterprise landscape via LeanIX to personalize findings
- Classify each requirement as Fit / Partial Fit / Gap with justification
- Recommend the right solution approach: SAP Product, BTP Extension (CAP), SAP Build template, n8n Workflow, or AI Agent
- Discover relevant SAP APIs and MCP servers using `ekx_api_discovery` and `ums_get_mcp`
- Generate a structured Markdown Fit-Gap report with fit table, architecture section, and Fast Track implementation approach
- Support interactive conversational Q&A on findings via A2A protocol
- Cover the full SAP Suite (S/4HANA, SuccessFactors, Ariba, BTP, Concur, IBP)

### Non-Goals (Out of Scope)

- PDF generation (Markdown output only; PDF conversion is a downstream step)
- Automated SAP system configuration or customization
- Real-time SAP product catalog synchronization (product knowledge embedded in agent instructions)
- Integration with SAP Solution Manager or JIRA for implementation tracking
- Financial business case or TCO calculation

---

## Requirements

### Must-Have Requirements

**R1: Business Requirement Intake**
- **Problem to Solve**: Architects need a frictionless way to submit customer requirements to the agent without rigid structured forms
- **User Story**: As an SAP solution architect, I need to describe customer business requirements in natural language so that I can start an analysis without pre-formatting my input
- **Acceptance Criteria**:
  - Given free-text or structured input describing business requirements, when submitted to the agent, then the agent confirms understanding and lists the identified requirements before proceeding
- **Maps to Objective**: 1, 2
- **Priority Rank**: 1

**R2: SAP RBA Mapping**
- **Problem to Solve**: Requirements must be anchored to SAP's standardized business process hierarchy to ensure consistent analysis
- **User Story**: As an architect, I need each requirement mapped to the SAP Reference Business Architecture so that my findings are grounded in SAP's standard process model
- **Acceptance Criteria**:
  - Given a requirement, when the agent calls `ekx_bp_mapping`, then it returns an E2E process, phase, sub-process, and business activity with URIs
  - The Business Architecture section of the report includes the mapped hierarchy
- **Maps to Objective**: 1, 2
- **Priority Rank**: 2

**R3: Fit-Gap Classification**
- **Problem to Solve**: Each requirement must be evaluated against actual SAP product capabilities, not consultant memory
- **User Story**: As an architect, I need each requirement classified as Fit, Partial Fit, or Gap so that I can clearly communicate what is covered by standard SAP and what requires custom development
- **Acceptance Criteria**:
  - Given mapped sub-process URIs, when the agent calls `ekx_fit_gap`, then it returns SAP products and capabilities with mandatory/optional coverage annotations
  - Each requirement in the output table is labeled Fit / Partial Fit / Gap with the supporting product or capability name
- **Maps to Objective**: 1, 2
- **Priority Rank**: 3

**R4: Solution Recommendation**
- **Problem to Solve**: Gaps need actionable recommendations, not just identification
- **User Story**: As an architect, I need each gap to include a recommended solution approach so that I can estimate build effort and communicate options to the customer
- **Acceptance Criteria**:
  - For each Gap, the agent recommends one or more of: SAP standard product configuration, BTP Extension (CAP), SAP Build template, n8n Workflow, AI Agent
  - Recommendations include the relevant SAP product or BTP service name
- **Maps to Objective**: 1, 2, 4
- **Priority Rank**: 4

**R5: Structured Report Generation**
- **Problem to Solve**: Architects need a shareable, structured output they can present to customers and use in architecture decisions
- **User Story**: As an architect, I need the agent to produce a complete Markdown Fit-Gap report so that I can share findings with the customer without manual formatting
- **Acceptance Criteria**:
  - Report includes: executive summary, business architecture section, Fit-Gap table, recommendation section with solution categories, Fast Track implementation approach
  - Report is produced in well-formatted Markdown
- **Maps to Objective**: 2
- **Priority Rank**: 5

**R6: Customer Landscape Integration**
- **Problem to Solve**: Generic recommendations ignore what the customer already has in their landscape
- **User Story**: As an architect, I need the agent to query the customer's LeanIX landscape so that recommendations are personalized to their existing applications and capabilities
- **Acceptance Criteria**:
  - Agent calls `leanix_get_applications`, `leanix_search_fact_sheet_by_name`, and `leanix_get_fact_sheet_details` to retrieve relevant applications and capabilities
  - Fit-Gap report includes a landscape context section noting which existing applications are relevant
- **Maps to Objective**: 1, 2
- **Priority Rank**: 6

**R7: Interactive Q&A Mode**
- **Problem to Solve**: After report generation, architects need to explore specific findings without re-running the full analysis
- **User Story**: As an architect, I need to ask follow-up questions about specific requirements or recommendations so that I can prepare for customer questions during the workshop
- **Acceptance Criteria**:
  - Agent maintains context across conversation turns
  - Follow-up questions about any finding return consistent, context-aware answers
- **Maps to Objective**: 3
- **Priority Rank**: 7

**R8: Full SAP Suite Coverage**
- **Problem to Solve**: Architects work across all SAP domains; partial coverage creates blind spots
- **User Story**: As an architect, I need the agent to have knowledge of the full SAP Suite so that I can use it for any customer engagement regardless of the SAP product in scope
- **Acceptance Criteria**:
  - Agent can classify requirements related to S/4HANA FI/MM/SD/PP/WM, SuccessFactors, Ariba, BTP, SAP Build, Concur, and IBP
- **Maps to Objective**: 4
- **Priority Rank**: 8

---

## Solution Architecture

**Architecture Overview:**  
A Python-based AI Agent deployed on SAP App Foundation, implementing the A2A protocol. The agent orchestrates calls to EKX knowledge graph tools, LeanIX landscape MCP tools, and a curated SAP product portfolio knowledge base. It maintains conversation state for interactive Q&A and produces structured Markdown output artifacts.

**Key Components:**

- **Agent Core**: Python A2A agent with system prompt encoding SAP product portfolio knowledge and fit-gap methodology
- **EKX Tool Suite**: `ekx_bp_mapping`, `ekx_fit_gap`, `ekx_api_discovery` — maps requirements to SAP RBA and identifies capability coverage
- **LeanIX Tool Suite**: `leanix_search_fact_sheet_by_name`, `leanix_get_applications`, `leanix_get_fact_sheet_details`, `leanix_get_initiatives` — customer landscape personalization
- **UMS MCP Resolver**: `ums_get_mcp` — checks for MCP server availability per discovered API ORD ID
- **Report Generator**: Agent output formatter producing structured Markdown Fit-Gap reports
- **SAP Product Knowledge Base**: Embedded reference in agent system prompt covering the full SAP Suite

**Integration Points:**

- EKX / SAP Build Knowledge Graph: Read-only, on-demand per analysis run
- LeanIX: Read-only, on-demand per analysis run
- SAP App Foundation runtime: Hosting and A2A protocol endpoint

**Deployment Environments:**

- Dev: Local agent runner for development and testing
- Prod: SAP App Foundation with ORD endpoint for Joule discoverability

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
- The agent is designed with extension points allowing additional SAP domain knowledge modules to be added (e.g., industry-specific RBA mappings, additional product domains)
- Tool list is configurable — future tools (e.g., SAP Store catalog lookup, SAP Best Practice content retrieval) can be added without restructuring the agent
- Agent instructions support overlay/extension patterns for customer-specific product portfolio customizations

**Business Step Instrumentation:**
- All five business milestones (see Milestones section) must emit structured OpenTelemetry log statements
- Log pattern: `[MILESTONE_ID].[achieved|missed]: [description]`
- Milestone spans must be created for each business step to enable observability dashboards per analysis run

### Automation & Agent Behaviour

**Automation Level:** Autonomous AI Agent with human-in-the-loop for report review

**Actions the system performs without human approval:**
- Calling EKX tools to map requirements to SAP RBA
- Calling LeanIX tools to query the customer landscape
- Classifying requirements as Fit / Partial Fit / Gap
- Generating the Fit-Gap report and recommendations

**Actions that require human review or approval:**
- Final report sign-off before sharing with the customer
- Override of any Fit/Gap classification disputed by the architect

**Model or engine used:** LLM via SAP Generative AI Hub (GPT-4o or equivalent)

**Knowledge & data sources accessed:**
- EKX / SAP Build Knowledge Graph: SAP RBA hierarchy and product capability coverage (read-only)
- LeanIX: Customer enterprise landscape — applications, capabilities, initiatives (read-only)
- SAP product portfolio reference: Embedded in agent system prompt (static, updated per release)

**Tools or connectors invoked:**
- `ekx_bp_mapping`: Maps business challenge to RBA hierarchy — read-only
- `ekx_fit_gap`: Returns SAP products covering sub-processes — read-only
- `ekx_api_discovery`: Discovers API ORD IDs for relevant business domains — read-only
- `ums_get_mcp`: Resolves MCP server ORD IDs from API ORD IDs — read-only
- `leanix_search_fact_sheet_by_name`: Searches LeanIX fact sheets by name — read-only
- `leanix_get_applications`: Retrieves applications by capability or relation — read-only
- `leanix_get_fact_sheet_details`: Retrieves full details for a fact sheet — read-only
- `leanix_get_initiatives`: Retrieves initiative data linked to capabilities — read-only

**Guardrails & fail-safes:**
- Agent never modifies any system data (all tools are read-only)
- If `ekx_bp_mapping` fails, agent proceeds with LeanIX investigation and SAP product knowledge, informing the user that RBA mapping was unavailable
- If `ekx_fit_gap` fails, agent uses embedded product portfolio knowledge and marks fit evidence as "estimated"
- Confidence below threshold: agent flags uncertain classifications with "Maybe" in the Gap column and explains the uncertainty

---

## Milestones

### M1: Requirement Intake

- **Description**: Customer business requirements received, parsed, and confirmed by the agent
- **Achieved when**: Agent lists the identified requirements and the user confirms before analysis proceeds
- **Log on achievement**: `M1.achieved: requirement intake complete, N requirements identified`
- **Log on miss**: `M1.missed: requirement intake did not complete or user input was ambiguous`

### M2: RBA Mapping

- **Description**: Requirements successfully mapped to SAP Reference Business Architecture hierarchy
- **Achieved when**: `ekx_bp_mapping` returns at least one E2E process and sub-process URI for the submitted requirements
- **Log on achievement**: `M2.achieved: RBA mapping complete, E2E process identified as [E2E_NAME]`
- **Log on miss**: `M2.missed: ekx_bp_mapping returned no result or error; proceeding without RBA hierarchy`

### M3: Fit-Gap Classification

- **Description**: Each requirement classified as Fit, Partial Fit, or Gap with supporting SAP product evidence
- **Achieved when**: `ekx_fit_gap` returns capability coverage for at least one sub-process and all requirements have a classification
- **Log on achievement**: `M3.achieved: fit-gap classification complete, N fits, M gaps identified`
- **Log on miss**: `M3.missed: ekx_fit_gap returned no capability data; classification based on embedded knowledge only`

### M4: Solution Recommendation

- **Description**: A recommended solution approach determined for each Gap requirement
- **Achieved when**: Each Gap requirement has at least one recommendation with a solution category and SAP product or BTP service name
- **Log on achievement**: `M4.achieved: solution recommendations complete for all N gaps`
- **Log on miss**: `M4.missed: unable to generate recommendation for one or more gaps`

### M5: Report Generation

- **Description**: Complete Fit-Gap report produced in structured Markdown format
- **Achieved when**: Report artifact is written with all required sections: executive summary, business architecture, Fit-Gap table, recommendations, and Fast Track implementation approach
- **Log on achievement**: `M5.achieved: fit-gap report generated successfully`
- **Log on miss**: `M5.missed: report generation failed or produced incomplete output`

---

## Risks, Assumptions, and Dependencies

### Risks

- EKX tools (`ekx_bp_mapping`, `ekx_fit_gap`) are subject to availability issues; agent must gracefully degrade to embedded knowledge
- SAP product portfolio knowledge embedded in the system prompt may become stale as SAP releases new capabilities
- LeanIX landscape data quality depends on the customer's maintenance discipline — incomplete data leads to less personalized output

### Assumptions

- The target deployment environment is SAP App Foundation with access to EKX MCP tools and LeanIX MCP tools
- SAP Generative AI Hub access is available for LLM inference
- The agent will be used by qualified SAP architects who can review and validate AI-generated classifications

### Dependencies

- EKX MCP server availability and stability
- LeanIX MCP server with populated customer landscape data
- SAP App Foundation runtime for A2A deployment
- SAP Generative AI Hub for LLM access

---

## Appendix

### References

- [SAP Reference Business Architecture (RBA)](https://www.sap.com/products/business-technology-platform/reference-architecture.html)
- [SAP App Foundation Agent Runtime](https://help.sap.com/docs/app-foundation)
- [LeanIX Enterprise Architecture Tool](https://www.leanix.net)
- [SAP Build Knowledge Graph / EKX](https://www.sap.com/products/technology-platform/build.html)
- [SAP BTP Extension Model](https://help.sap.com/docs/btp)
