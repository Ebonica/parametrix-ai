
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
    goal: str,
    context: str,
    focus: list[str],
    depth: str,
) -> list[dict]:
    """Discover candidate parameters for an industry and optimization goal."""
    return discover_parameters(
        industry=industry,
        focus=focus,
        depth=depth,
        goal=goal,
        context=context,
    )


@mcp.tool()
def validate_parameters(parameters: list[dict]) -> list[dict]:
    """Generate validation checks for a candidate parameter set."""
    return validate_parameter_definitions(parameters)


@mcp.tool()
def analyze_parameter_dependencies() -> list[dict]:
    """Return potential parameter relationships and suggested test methods."""
    return map_dependencies()


@mcp.tool()
def generate_recommendations(
    goal: str,
    parameters: list[dict],
) -> list[str]:
    """Generate rule-based recommendations for the stated optimization goal."""
    return recommend_actions(goal, parameters)


if __name__ == "__main__":
    mcp.run(transport="stdio")
