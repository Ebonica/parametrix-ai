
from mcp.server.fastmcp import FastMCP

from .tools import (
    discover_parameters,
    validate_parameter_definitions,
    map_dependencies,
    recommend_actions,
)

mcp = FastMCP("PARAMETRIX Parameter Intelligence Server")


@mcp.tool()
def discover_domain_parameters(
    industry: str,
    focus: list[str],
    depth: str,
) -> list[dict]:
    """Discover candidate parameters for an industry and selected focus areas."""

    return discover_parameters(
        industry=industry,
        focus=focus,
        depth=depth,
    )


@mcp.tool()
def validate_parameter_set(
    parameters: list[dict],
) -> list[dict]:
    """Generate validation checks for candidate parameter definitions."""

    return validate_parameter_definitions(parameters)


@mcp.tool()
def analyze_parameter_dependencies() -> list[dict]:
    """Return proposed relationships between parameters."""

    return map_dependencies()


@mcp.tool()
def generate_parameter_recommendations(
    goal: str,
    parameters: list[dict],
) -> list[str]:
    """Generate recommendations based on the goal and candidate parameters."""

    return recommend_actions(
        goal=goal,
        parameters=parameters,
    )


if __name__ == "__main__":
    mcp.run()
