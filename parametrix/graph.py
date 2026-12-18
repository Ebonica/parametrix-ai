
import json
from typing import Any, TypedDict

from langgraph.graph import StateGraph, END

from parametrix.mcp_client import run_mcp_tools


class ParametrixState(TypedDict, total=False):
    industry: str
    goal: str
    focus: list[str]
    depth: str
    context: str

    parameters: list[dict[str, Any]]
    validation: list[dict[str, Any]]
    dependencies: list[dict[str, Any]]
    recommendations: list[str]

    error: str


def normalize_result(result: Any) -> Any:
    """
    Normalize MCP results that may arrive as JSON strings,
    dictionaries, lists, or wrapped tool outputs.
    """
    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return result

    return result


def normalize_list(result: Any, key: str | None = None) -> list:
    """
    Ensure the MCP tool result is a Python list.
    Supports JSON-encoded lists and optional dictionary wrappers.
    """
    result = normalize_result(result)

    if isinstance(result, dict) and key:
        result = result.get(key, result)

    if isinstance(result, str):
        result = normalize_result(result)

    if isinstance(result, list):
        return result

    if result is None:
        return []

    raise TypeError(
        f"Expected a list from MCP tool, got {type(result).__name__}"
    )


def discover_node(state: ParametrixState) -> dict:
    """
    MCP tool: discover_domain_parameters

    Underlying Python function:
    discover_parameters(industry, focus, depth, goal, context)
    """
    result = run_mcp_tools(
        "discover_domain_parameters",
        {
            "industry": state.get("industry", ""),
            "focus": state.get("focus", ["Technical", "Operational"]),
            "depth": state.get("depth", "standard"),
            "goal": state.get("goal", ""),
            "context": state.get("context", ""),
        },
    )

    parameters = normalize_list(result, "parameters")

    return {"parameters": parameters}


def validate_node(state: ParametrixState) -> dict:
    """
    MCP tool: validate_parameters

    Underlying Python function:
    validate_parameter_definitions(parameters: list[dict])

    Ensure parameters are a real list, not a JSON string.
    """
    parameters = state.get("parameters", [])

    if isinstance(parameters, str):
        parameters = normalize_result(parameters)

    if not isinstance(parameters, list):
        raise TypeError(
            "Validation expects parameters as a list of dictionaries."
        )

    result = run_mcp_tools(
        "validate_parameters",
        {
            "parameters": parameters,
        },
    )

    validation = normalize_list(result, "validation")

    return {"validation": validation}


def dependency_node(state: ParametrixState) -> dict:
    """
    MCP tool: analyze_parameter_dependencies

    Underlying Python function:
    map_dependencies() -> list[dict]

    This function accepts no arguments.
    """
    result = run_mcp_tools(
        "analyze_parameter_dependencies",
        {},
    )

    dependencies = normalize_list(result, "dependencies")

    return {"dependencies": dependencies}


def recommendation_node(state: ParametrixState) -> dict:
    """
    MCP tool: generate_recommendations

    Underlying Python function:
    recommend_actions(goal, parameters)
    """
    parameters = state.get("parameters", [])

    if isinstance(parameters, str):
        parameters = normalize_result(parameters)

    if not isinstance(parameters, list):
        parameters = []

    result = run_mcp_tools(
        "generate_recommendations",
        {
            "goal": state.get("goal", ""),
            "parameters": parameters,
        },
    )

    recommendations = normalize_list(
        result,
        "recommendations",
    )

    return {"recommendations": recommendations}


def build_graph():
    """
    Build the Parametrix MCP-powered workflow.
    """
    workflow = StateGraph(ParametrixState)

    workflow.add_node("discover", discover_node)
    workflow.add_node("validate", validate_node)
    workflow.add_node("dependencies", dependency_node)
    workflow.add_node("recommendations", recommendation_node)

    workflow.set_entry_point("discover")

    workflow.add_edge("discover", "validate")
    workflow.add_edge("validate", "dependencies")
    workflow.add_edge("dependencies", "recommendations")
    workflow.add_edge("recommendations", END)

    return workflow.compile()


parametrix_graph = build_graph()


def run_parametrix(
    industry: str,
    goal: str,
    focus: str | list[str] | None = None,
    depth: str = "standard",
    context: str = "",
) -> dict:
    """
    Run the complete Parametrix workflow.

    Compatible with existing app.py calls:
        run_parametrix(industry, goal)

    Also supports:
        run_parametrix(industry, goal, focus, depth, context)
    """

    if isinstance(focus, str):
        focus = [
            item.strip()
            for item in focus.split(",")
            if item.strip()
        ]

    if not focus:
        focus = ["Technical", "Operational"]

    initial_state: ParametrixState = {
        "industry": industry,
        "goal": goal,
        "focus": focus,
        "depth": depth,
        "context": context,
    }

    result = parametrix_graph.invoke(initial_state)

    return {
        "parameters": result.get("parameters", []),
        "validation": result.get("validation", []),
        "dependencies": result.get("dependencies", []),
        "recommendations": result.get("recommendations", []),
        "error": result.get("error", ""),
    }
