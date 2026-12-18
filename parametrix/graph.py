
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from .mcp_client import run_mcp_tools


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
    result = run_mcp_tools([
        (
            "discover_domain_parameters",
            {
                "industry": state["industry"],
                "goal": state["goal"],
                "context": state.get("context", ""),
                "focus": state.get("focus", ["Technical", "Operational"]),
                "depth": state.get("depth", "Standard"),
            },
        )
    ])

    return {
        "parameters": result["discover_domain_parameters"]
    }


def validation_node(state: State):
    result = run_mcp_tools([
        (
            "validate_parameters",
            {
                "parameters": state["parameters"]
            },
        )
    ])

    return {
        "validation": result["validate_parameters"]
    }


def dependency_node(state: State):
    result = run_mcp_tools([
        ("analyze_parameter_dependencies", {})
    ])

    return {
        "dependencies": result["analyze_parameter_dependencies"]
    }


def recommendation_node(state: State):
    result = run_mcp_tools([
        (
            "generate_recommendations",
            {
                "goal": state["goal"],
                "parameters": state["parameters"],
            },
        )
    ])

    return {
        "recommendations": result["generate_recommendations"],
        "risks": [
            "Parameters are generic candidates and require domain-specific verification.",
            "Dependency relationships are hypotheses and do not establish causality.",
            "Measurement sources, units, operating ranges, and safety requirements need confirmation.",
            "Recommendations must be reviewed before real-world implementation.",
        ],
    }


def report_node(state: State):
    return {
        "summary": (
            f"PARAMETRIX workflow completed for {state['industry']}. "
            f"Goal: {state['goal']}. "
            f"Produced {len(state['parameters'])} candidate parameters, "
            f"{len(state['validation'])} validation plans and "
            f"{len(state['dependencies'])} relationship hypotheses. "
            f"Analysis tools were executed through the MCP protocol "
            f"and orchestrated by LangGraph."
        )
    }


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
        "depth": depth,
    })

