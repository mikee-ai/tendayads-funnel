"""All subagent specs in one place."""
from __future__ import annotations

from src.agents.loop import AgentSpec

ORCHESTRATOR = AgentSpec(
    name="orchestrator",
    system_prompt_file="orchestrator.system.md",
)

OFFER_COACH = AgentSpec(
    name="offer_coach",
    system_prompt_file="offer_coach.system.md",
)

AD_WRITER = AgentSpec(
    name="ad_writer",
    system_prompt_file="ad_writer.system.md",
)

CAMPAIGN_LAUNCHER = AgentSpec(
    name="campaign_launcher",
    system_prompt_file="campaign_launcher.system.md",
    use_computer=True,
)

LEAD_RESPONDER = AgentSpec(
    name="lead_responder",
    system_prompt_file="lead_responder.system.md",
    use_computer=True,
)

DASHBOARD_ANALYST = AgentSpec(
    name="dashboard_analyst",
    system_prompt_file="dashboard_analyst.system.md",
)

BY_NAME = {
    a.name: a
    for a in (
        ORCHESTRATOR,
        OFFER_COACH,
        AD_WRITER,
        CAMPAIGN_LAUNCHER,
        LEAD_RESPONDER,
        DASHBOARD_ANALYST,
    )
}
