# CRITICAL: Initialize telemetry BEFORE importing AI frameworks
from sap_cloud_sdk.aicore import set_aicore_config
from sap_cloud_sdk.core.telemetry import auto_instrument

set_aicore_config()
auto_instrument()

import logging
import os

import click
import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

from agent_executor import AgentExecutor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "5000"))


@click.command()
@click.option("--host", default=HOST)
@click.option("--port", default=PORT)
def main(host: str, port: int):
    skill = AgentSkill(
        id="fit-gap-analysis",
        name="SAP Fit-Gap Analyst",
        description=(
            "Accepts customer business requirements, maps them to SAP Reference Business Architecture "
            "using ekx_bp_mapping, identifies standard SAP coverage via ekx_fit_gap, queries LeanIX "
            "for customer landscape context, classifies each requirement as Fit/Partial Fit/Gap, "
            "and generates a complete structured Fit-Gap report with solution recommendations."
        ),
        tags=["fit-gap", "sap", "enterprise-architecture", "s4hana", "btp"],
        examples=[
            "Analyze my procurement automation requirements for SAP fit",
            "Identify gaps between our business requirements and standard S/4HANA capabilities",
            "Generate a fit-gap report for our HR transformation requirements",
        ],
    )
    agent_card = AgentCard(
        name="SAP Fit-Gap Analyst",
        description=(
            "SAP Enterprise Architect AI Agent that maps customer business requirements to SAP "
            "Reference Business Architecture, classifies each as Fit / Partial Fit / Gap, recommends "
            "standard SAP solutions or BTP extensions, and generates structured Markdown Fit-Gap "
            "reports with Fast Track implementation approaches."
        ),
        url=os.environ.get("AGENT_PUBLIC_URL", f"http://{host}:{port}/"),
        version="1.0.0",
        default_input_modes=["text", "text/plain"],
        default_output_modes=["text", "text/plain"],
        capabilities=AgentCapabilities(streaming=True, push_notifications=False),
        skills=[skill],
    )
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=DefaultRequestHandler(
            agent_executor=AgentExecutor(),
            task_store=InMemoryTaskStore(),
        ),
    )
    logger.info(f"Starting A2A server at http://{host}:{port}")
    uvicorn.run(server.build(), host=host, port=port)


if __name__ == "__main__":
    main()
