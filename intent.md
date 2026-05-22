# SAP Enterprise Architect AI Agent — Fit-Gap Analysis

SAP Fit-Gap Analyst — an AI agent that maps customer business requirements to the full SAP product suite, identifies standard fits and gaps, and generates structured architecture recommendation reports.

## Business challenge

Enterprise architects and SAP solution consultants need to rapidly assess whether a customer's business requirements can be met by standard SAP capabilities or require custom development / BTP extensions. Today this analysis is largely manual, inconsistent, and time-consuming. The challenge is to build an AI agent that:
- Understands free-text or structured customer business requirements
- Automatically maps them to SAP's Reference Business Architecture (RBA) and product capabilities
- Classifies each requirement as Fit (covered by standard SAP) or Gap (requires extension/customization)
- Recommends the right SAP solution: standard product, SAP Store/Build template, or SAP BTP extension
- Produces both a structured written report (Markdown) and interactive Q&A responses

## Key Milestones

1. **Requirement Intake** — Customer business requirements received and understood by the agent (free text or structured input)
2. **RBA Mapping** — Requirements mapped to SAP Reference Business Architecture hierarchy (E2E process, phases, sub-processes, business activities)
3. **Fit-Gap Classification** — Each requirement classified as Fit (standard SAP), Partial Fit, or Gap (requires customization/extension)
4. **Solution Recommendation** — Recommended approach determined for each requirement (SAP product, BTP extension, SAP Build, n8n workflow, AI agent)
5. **Report Generation** — Structured Fit-Gap report generated with architecture diagram description, implementation Fast Track approach, and next steps

## Business Architecture (RBA)

### End-to-End Process

Governance (IT Management)

### Process Hierarchy

```
Governance (E2E)
└── IT Management
    └── IT Strategy and Architecture
        └── Enterprise Architecture Management
            └── Business Requirements Analysis
            └── SAP Capability Mapping
            └── Fit-Gap Assessment
            └── Solution Architecture Design
        └── Solution Selection and Design
            └── SAP Product Evaluation
            └── BTP Extension Planning
            └── Implementation Roadmap Definition
```

### Summary

The user's challenge maps to the IT Management / Enterprise Architecture Management sub-process within the Governance E2E, specifically the activities of mapping business needs to SAP IT solutions and supporting enterprise transformation. The agent automates the most knowledge-intensive steps of this process using LeanIX, SAP EKX (RBA knowledge graph), and SAP product portfolio intelligence.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | Gap? | Notes / assumptions |
| ---------------------- | ----------------------- | ---------- | ----------------- | ---- | ------------------- |
| Intake and understand customer business requirements (free text / structured) | SAP AI Core (LLM-based NLU) | — | — | No | Handled via AI Agent conversational capability using LLM |
| Map requirements to SAP RBA hierarchy | EKX BP Mapping tool (`ekx_bp_mapping`) | — | — | No | Tool available in MCP server; maps challenge to E2E / sub-process / activity URIs |
| Identify standard SAP product capabilities covering each requirement | EKX Fit-Gap tool (`ekx_fit_gap`), SAP Build Knowledge Graph | — | — | No | Tool returns products + capabilities with mandatory/optional coverage per sub-process |
| Discover relevant SAP APIs and MCP servers | EKX API Discovery (`ekx_api_discovery`), UMS (`ums_get_mcp`) | — | — | No | Toolchain already available for API ORD ID lookup and MCP server resolution |
| Query customer enterprise landscape (apps, capabilities, interfaces) | LeanIX MCP tools (`leanix_get_applications`, `leanix_get_fact_sheet_details`) | — | — | No | LeanIX landscape data available via MCP; Enterprise Architecture Mgmt capability confirmed in landscape |
| Classify requirements as Fit / Gap / Partial Fit | Agent reasoning over EKX + LeanIX results | — | — | No | AI Agent applies classification logic using tool outputs |
| Recommend SAP products, BTP extensions, SAP Build templates, n8n workflows | Agent knowledge base + SAP product portfolio reference | — | — | Maybe | Agent must maintain up-to-date SAP product portfolio knowledge; no live product catalog API found |
| Generate structured Markdown/PDF Fit-Gap report | Agent output formatting | — | — | No | Agent writes Markdown report; PDF conversion is a custom output step |
| Interactive Q&A on fit-gap findings | Agent conversational capability (A2A protocol) | — | — | No | Supported natively by the AI Agent runtime |
| Support full SAP Suite scope (S/4HANA, SuccessFactors, Ariba, BTP, Concur, IBP) | SAP product portfolio reference embedded in agent instructions | — | — | Maybe | Requires comprehensive SAP product knowledge encoding in agent system prompt and tools |

### Key findings
- The `ekx_bp_mapping`, `ekx_fit_gap`, and `ekx_api_discovery` EKX tools are the core intelligence backbone — all are available as MCP tools and must be primary tool calls in the agent
- LeanIX MCP tools provide customer-specific landscape context (applications, capabilities, initiatives) enabling personalized fit-gap analysis
- No standard SAP product natively performs AI-driven fit-gap analysis — this is a genuine greenfield AI Agent build
- The `Enterprise Architecture Management` business capability (BC683) exists in the LeanIX workspace but has no linked applications, confirming an unmet capability gap
- The agent must encode a comprehensive SAP product portfolio reference (S/4HANA modules, SuccessFactors, Ariba, BTP, Concur, IBP) directly in its system instructions
- PDF report generation is a gap — Markdown output is covered natively; PDF conversion requires a utility step

## Recommendations

### SAP Fit-Gap Analyst — Pro-Code AI Agent on SAP App Foundation

#### Executive Summary

Build a pro-code Python AI Agent (A2A protocol) deployed on SAP App Foundation that automates the entire enterprise fit-gap analysis workflow. The agent uses the EKX knowledge graph tools, LeanIX landscape intelligence, and a curated SAP product portfolio knowledge base to assess customer requirements, classify fit/gaps, and produce structured architecture recommendation reports.

#### Recommended Solution

A Python-based AI Agent with the following capabilities:
- **Tool integration**: `ekx_bp_mapping`, `ekx_fit_gap`, `ekx_api_discovery`, `ums_get_mcp`, `leanix_get_applications`, `leanix_get_fact_sheet_details`, `leanix_search_fact_sheet_by_name`, `leanix_get_initiatives`
- **SAP product portfolio knowledge**: Embedded reference covering S/4HANA (FI, MM, SD, PP, WM, HR), SuccessFactors, Ariba, BTP, SAP Build, Concur, IBP, SAP AI Core
- **Report generation**: Structured Markdown output with Fit/Gap table, architecture recommendation section, implementation Fast Track, and SAP solution categories
- **Interactive mode**: A2A protocol conversational interface for on-demand drill-down and Q&A on findings
- **Deployment**: SAP App Foundation runtime with ORD endpoint for Joule discoverability
- OpenTelemetry instrumentation at each key milestone for observability

#### Recommended solution category

AI Agent

#### Intent fit
92%
