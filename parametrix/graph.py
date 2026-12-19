
import json
from typing import Any, TypedDict

from langgraph.graph import StateGraph, END

from parametrix.mcp_client import run_mcp_tools


# ---------------------------------------------------------
# PARAMETRIX STATE
# ---------------------------------------------------------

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
    result = run_mcp_tools([(tool_name, arguments)])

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
    if isinstance(result, str):
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return result

    return result


def normalize_list(result: Any) -> list:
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
        f"Expected list from MCP tool, got "
        f"{type(result).__name__}: {result}"
    )


# ---------------------------------------------------------
# PARAMETER INTEGRITY
# ---------------------------------------------------------

def normalize_parameter_records(parameters: list) -> list:
    """
    Validate parameter structure and prevent duplicate names
    with conflicting definitions, units, or types.

    Does not invent or replace parameter definitions.
    """

    normalized = []
    seen = {}

    required_fields = [
        "name",
        "definition",
        "unit",
        "type",
    ]

    for index, parameter in enumerate(parameters):

        if not isinstance(parameter, dict):
            raise TypeError(
                f"Parameter at index {index} is not a dictionary. "
                f"Received: {parameter}"
            )

        record = dict(parameter)

        for field in required_fields:
            value = record.get(field)

            if value is None or not str(value).strip():
                raise ValueError(
                    f"Parameter at index {index} has missing "
                    f"or empty field '{field}'. "
                    f"Record: {record}"
                )

            record[field] = str(value).strip()

        key = " ".join(record["name"].lower().split())

        if key in seen:
            previous = seen[key]

            for field in ["definition", "unit", "type"]:
                if previous[field] != record[field]:
                    raise ValueError(
                        f"Conflicting duplicate parameter "
                        f"'{record['name']}'. "
                        f"Field '{field}' differs between records. "
                        f"First='{previous[field]}', "
                        f"Second='{record[field]}'."
                    )

            # Skip duplicate records with identical metadata.
            continue

        seen[key] = record
        normalized.append(record)

    return normalized


# ---------------------------------------------------------
# DISCOVERY NODE
# ---------------------------------------------------------

def discover_node(state: ParametrixState) -> dict:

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

    # Debug: Inspect raw MCP discovery response.
    print("\n========== MCP DISCOVERY RESULT ==========")

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
            default=str,
        )
    )

    print("=========================================\n")

    parameters = normalize_list(result)

    # Debug: Inspect normalized parameter records.
    print("\n========== NORMALIZED PARAMETERS ==========")

    print(
        json.dumps(
            parameters,
            indent=2,
            ensure_ascii=False,
            default=str,
        )
    )

    print("==========================================\n")

    parameters = normalize_parameter_records(parameters)

    return {
        "parameters": parameters
    }


# ---------------------------------------------------------
# VALIDATION NODE
# ---------------------------------------------------------

def validate_node(state: ParametrixState) -> dict:

    parameters = state.get("parameters", [])

    result = call_mcp_tool(
        "validate_parameters",
        {
            "parameters": parameters,
        },
    )

    validation = normalize_list(result)

    # Align validation records to discovered parameter names.
    parameter_names = {
        " ".join(
            p.get("name", "").lower().split()
        )
        for p in parameters
    }

    filtered_validation = []

    for item in validation:

        if not isinstance(item, dict):
            continue

        name = item.get("parameter", "")

        key = " ".join(
            str(name).lower().split()
        )

        if key in parameter_names:
            filtered_validation.append(item)

    return {
        "validation": filtered_validation
    }


# ---------------------------------------------------------
# DEPENDENCY NODE
# ---------------------------------------------------------

def dependency_node(state: ParametrixState) -> dict:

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

    parameters = state.get("parameters", [])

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

    workflow = StateGraph(ParametrixState)

    workflow.add_node(
        "discover",
        discover_node,
    )

    workflow.add_node(
        "validate",
        validate_node,
    )

    workflow.add_node(
        "dependencies",
        dependency_node,
    )

    workflow.add_node(
        "recommendations",
        recommendation_node,
    )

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

    if isinstance(focus, str):
        focus = [
            item.strip()
            for item in focus.split(",")
            if item.strip()
        ]

    if not focus:
        focus = [
            "Technical",
            "Operational",
        ]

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
