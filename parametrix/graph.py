
from typing import TypedDict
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
    parameters = discover_parameters(
        industry=state.get("industry", "General Industry"),
        focus=state.get("focus", ["Technical", "Operational"]),
        depth=state.get("depth", "Standard"),
        goal=state.get("goal", ""),
        context=state.get("context", ""),
    )

    return {"parameters": parameters}


def validation_node(state: State):
    parameters = state.get("parameters", [])

    return {
        "validation": validate_parameter_definitions(parameters)
    }


def dependency_node(state: State):
    return {
        "dependencies": map_dependencies()
    }


def recommendation_node(state: State):
    goal = state.get("goal", "")
    parameters = state.get("parameters", [])

    recommendations = recommend_actions(goal, parameters)

    risks = [
        "Parameters are candidate indicators and require domain-specific verification.",
        "Dependency relationships are hypotheses and do not establish causality.",
        "Measurement sources and operating ranges must be confirmed using reliable data.",
        "Check applicable regulations, units, safety requirements and expert guidance.",
        "Recommendations should be evaluated before implementation in real operations.",
    ]

    return {
        "recommendations": recommendations,
        "risks": risks,
    }


def report_node(state: State):
    parameters = state.get("parameters", [])
    validation = state.get("validation", [])
    dependencies = state.get("dependencies", [])

    summary = (
        f"PARAMETRIX workflow completed for "
        f"{state.get('industry', 'General Industry')}. "
        f"Goal: {state.get('goal', '')}. "
        f"Produced {len(parameters)} candidate parameters, "
        f"{len(validation)} validation plans and "
        f"{len(dependencies)} relationship hypotheses."
    )

    return {"summary": summary}


def build_graph():
    graph = StateGraph(State)

    graph.add_node("discovery", discovery_node)
    graph.add_node("validation", validation_node)
    graph.add_node("dependency_map", dependency_node)
    graph.add_node("recommendations", recommendation_node)
    graph.add_node("report", report_node)

    graph.add_edge(START, "discovery")
    graph.add_edge("discovery", "validation")
    graph.add_edge("validation", "dependency_map")
    graph.add_edge("dependency_map", "recommendations")
    graph.add_edge("recommendations", "report")
    graph.add_edge("report", END)

    return graph.compile()


_graph = build_graph()


def run_parametrix(
    industry,
    goal,
    context="",
    focus=None,
    depth="Standard",
):
    return _graph.invoke({
        "industry": industry,
        "goal": goal,
        "context": context or "",
        "focus": focus or ["Technical", "Operational"],
        "depth": depth or "Standard",
    })
