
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


# ---------------------------------------------------------
# MCP HELPER
# ---------------------------------------------------------

def call_mcp_tool(tool_name: str, arguments: dict) -> Any:
    """
    Call one MCP tool using the actual mcp_client.py interface.

    run_mcp_tools expects:
        list[tuple[str, dict]]

    It returns:
        {tool_name: tool_result}
    """

    result = run_mcp_tools([
        (tool_name, arguments)
    ])

    if not isinstance(result, dict):
        raise TypeError(
            f"MCP client returned {type(result).__name__}, "
            "expected a dictionary."
        )

    if tool_name not in result:
        raise KeyError(
            f"MCP result does not contain '{tool_name}'. "
            f"Returned keys: {list(result.keys())}"
        )

    return result[tool_name]


# ---------------------------------------------------------
# RESULT NORMALIZATION
# ---------------------------------------------------------

def normalize_result(result: Any) -> Any:
    """
    Convert JSON strings into Python objects.
    """

    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return result

    return result


def normalize_list(result: Any) -> list:
    """
    Ensure the tool output is a Python list.

    Supports:
    - Python lists
    - JSON-encoded lists
    - Dictionaries containing common result wrappers
    """

    result = normalize_result(result)

    if isinstance(result, dict):
        for key in (
            "parameters",
            "validation",
            "dependencies",
            "recommendations",
            "results",
            "data",
        ):
            if key in result:
                result = normalize_result(result[key])
                break

    if isinstance(result, list):
        return result

    if result is None:
        return []

    raise TypeError(
        f"Expected a list from MCP tool, "
        f"got {type(result).__name__}: {result}"
    )


# ---------------------------------------------------------
# DISCOVERY NODE
# ---------------------------------------------------------

def discover_node(state: ParametrixState) -> dict:
    """
    MCP tool: discover_domain_parameters

    Underlying function:
    discover_parameters(industry, focus, depth, goal, context)
    """

    arguments = {
        "industry": state.get("industry", ""),
        "focus": state.get(
            "focus",
            ["Technical", "Operational"]
        ),
        "depth": state.get("depth", "standard"),
        "goal": state.get("goal", ""),
        "context": state.get("context", ""),
    }

    result = call_mcp_tool(
        "discover_domain_parameters",
        arguments,
    )

    parameters = normalize_list(result)

    if not all(isinstance(item, dict) for item in parameters):
        raise TypeError(
            "Discovery must return a list of parameter dictionaries."
        )

    return {
        "parameters": parameters
    }


# ---------------------------------------------------------
# VALIDATION NODE
# ---------------------------------------------------------

def validate_node(state: ParametrixState) -> dict:
    """
    MCP tool: validate_parameters

    Underlying function:
    validate_parameter_definitions(parameters)
    """

    parameters = normalize_result(
        state.get("parameters", [])
    )

    if not isinstance(parameters, list):
        raise TypeError(
            "Validation expects parameters as a Python list."
        )

    result = call_mcp_tool(
        "validate_parameters",
        {
            "parameters": parameters,
        },
    )

    validation = normalize_list(result)

    return {
        "validation": validation
    }


# ---------------------------------------------------------
# DEPENDENCY NODE
# ---------------------------------------------------------

def dependency_node(state: ParametrixState) -> dict:
    """
    MCP tool: analyze_parameter_dependencies

    Underlying function:
    map_dependencies()
    """

    result = call_mcp_tool(
        "analyze_parameter_dependencies",
        {},
    )

    dependencies = normalize_list(result)

    return {
        "dependencies": dependencies
    }


# ---------------------------------------------------------
# RECOMMENDATION NODE
# ---------------------------------------------------------


def recommendation_node(state: ParametrixState) -> dict:
    """
    MCP tool: generate_recommendations

    Underlying function:
    recommend_actions(goal, parameters)

    Supports both list output and newline-separated text output.
    """

    parameters = normalize_result(
        state.get("parameters", [])
    )

    if not isinstance(parameters, list):
        raise TypeError(
            "Recommendations require a Python list of parameters."
        )

    result = call_mcp_tool(
        "generate_recommendations",
        {
            "goal": state.get("goal", ""),
            "parameters": parameters,
        },
    )

    result = normalize_result(result)

    if isinstance(result, list):
        recommendations = result

    elif isinstance(result, str):
        recommendations = [
            line.strip()
            for line in result.splitlines()
            if line.strip()
        ]

    elif result is None:
        recommendations = []

    else:
        raise TypeError(
            f"Unexpected recommendation output type: "
            f"{type(result).__name__}"
        )

    return {
        "recommendations": recommendations
    }



# ---------------------------------------------------------
# LANGGRAPH WORKFLOW
# ---------------------------------------------------------

def build_graph():
    """
    Build the PARAMETRIX MCP-powered workflow.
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


# ---------------------------------------------------------
# MAIN APPLICATION ENTRY POINT
# ---------------------------------------------------------

def run_parametrix(
    industry: str,
    goal: str,
    focus: str | list[str] | None = None,
    depth: str = "standard",
    context: str = "",
) -> dict:
    """
    Run the complete PARAMETRIX workflow.

    Compatible with:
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
