
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END

from .tools import (
    discover_parameters,
    validate_parameter_definitions,
    map_dependencies,
    recommend_actions,
)


class State(TypedDict, total=False):
    industry: str
    goal: str
    context: str
    focus: list[str]
    depth: str
    parameters: list[dict]
    validation: list[dict]
    dependencies: list[dict]
    recommendations: list[str]
    risks: list[str]
    summary: str


def discovery_node(state: State):
    industry = state.get("industry", "General")
    focus = state.get("focus", ["Technical", "Operational"])
    depth = state.get("depth", "Standard")

    parameters = discover_parameters(
        industry,
        focus,
        depth,
    )

    return {
        "parameters": parameters,
    }


def validation_node(state: State):
    parameters = state.get("parameters", [])

    validation = validate_parameter_definitions(parameters)

    return {
        "validation": validation,
    }


def dependency_node(state: State):
    industry = state.get("industry", "General")
    goal = state.get("goal", "")
    parameters = state.get("parameters", [])

    dependencies = map_dependencies()

    # Attach the selected domain and goal to each
    # relationship hypothesis for traceability.
    enriched_dependencies = []

    for dependency in dependencies:
        if isinstance(dependency, dict):
            item = dependency.copy()

            item["industry"] = industry
            item["goal_context"] = goal
            item["evidence_status"] = (
                "Hypothesis - requires domain data validation"
            )

            enriched_dependencies.append(item)
        else:
            enriched_dependencies.append(dependency)

    return {
        "dependencies": enriched_dependencies,
    }


def recommendation_node(state: State):
    industry = state.get("industry", "General")
    goal = state.get("goal", "")
    context = state.get("context", "")
    parameters = state.get("parameters", [])

    recommendations = recommend_actions(
        goal,
        parameters,
    )

    risks = [
        f"Parameters are candidate variables for {industry}; "
        "verify relevance against actual domain data.",
        "Relationship hypotheses are not established causal proof.",
        "Validate parameter units, operating ranges, "
        "and measurement methods.",
        "Confirm safety and regulatory requirements "
        "before implementing recommendations.",
        "Use historical data or controlled experiments "
        "to validate proposed relationships.",
    ]

    if context:
        risks.append(
            "Additional user context was supplied. "
            "Confirm that the discovered parameters "
            "and recommendations address that context."
        )

    return {
        "recommendations": recommendations,
        "risks": risks,
    }


def report_node(state: State):
    industry = state.get("industry", "General")
    goal = state.get("goal", "")

    parameters = state.get("parameters", [])
    validation = state.get("validation", [])
    dependencies = state.get("dependencies", [])
    recommendations = state.get("recommendations", [])
    risks = state.get("risks", [])

    summary = (
        f"PARAMETRIX workflow completed for {industry}. "
        f"Goal: {goal}. "
        f"Produced {len(parameters)} candidate parameters, "
        f"{len(validation)} validation checks, "
        f"{len(dependencies)} relationship hypotheses, "
        f"{len(recommendations)} recommendations, "
        f"and {len(risks)} risk statements. "
        "Results require domain-specific verification "
        "before operational use."
    )

    return {
        "summary": summary,
    }


def build_graph():
    g = StateGraph(State)

    g.add_node("discovery", discovery_node)
    g.add_node("validation", validation_node)
    g.add_node("dependency_map", dependency_node)
    g.add_node("recommendations", recommendation_node)
    g.add_node("report", report_node)

    g.add_edge(START, "discovery")
    g.add_edge("discovery", "validation")
    g.add_edge("validation", "dependency_map")
    g.add_edge("dependency_map", "recommendations")
    g.add_edge("recommendations", "report")
    g.add_edge("report", END)

    return g.compile()


_graph = build_graph()


def run_parametrix(
    industry,
    goal,
    context="",
    focus=None,
    depth="Standard",
):
    return _graph.invoke(
        {
            "industry": industry,
            "goal": goal,
            "context": context,
            "focus": focus or ["Technical", "Operational"],
            "depth": depth,
        }
    )

