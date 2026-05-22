# SAP Fit-Gap Analyst

An SAP Enterprise Architect AI Agent that maps customer business requirements to SAP Reference Business Architecture, identifies Fit/Gap classifications, and generates structured architecture recommendation reports

## Overview

Uses A2A Protocol, LangGraph, LiteLLM, and Application Foundation SDK.

## Structure

- `app/main.py` - A2A server entry
- `app/agent_executor.py` - Request handling
- `app/agent.py` - Agent logic

## Local Development

Requires SAP Artifactory credentials. Use `sap-agent-run-local` skill for instructions.
