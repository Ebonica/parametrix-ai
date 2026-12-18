"""MCP-style domain tools exposed as plain functions for the LangGraph demo.
These functions can later be wrapped in an MCP server using FastMCP or the MCP SDK.
No network services or external model APIs are used in this starter.
"""
from .knowledge import PARAMETER_PATTERNS

def discover_parameters(industry: str, focus: list[str], depth: str="Standard") -> list[dict]:
    items=[]
    for area in focus:
        items.extend(PARAMETER_PATTERNS.get(area,[]))
    items.extend(PARAMETER_PATTERNS["Universal"])
    seen=set(); out=[]
    for item in items:
        if item["name"] not in seen:
            seen.add(item["name"])
            out.append({**item,"industry_relevance":f"Candidate for {industry}; confirm with domain data"})
    if depth=="Quick": out=out[:12]
    if depth=="Detailed": out=out[:35]
    return out

def validate_parameter_definitions(parameters: list[dict]) -> list[dict]:
    return [{"parameter":p["name"],"definition":p["definition"],"unit":p["unit"],
             "measurement_plan":"Identify a trusted data source, sensor, formula or survey",
             "checks":"Completeness, range, consistency, time alignment, baseline and owner"} for p in parameters]

def map_dependencies() -> list[dict]:
    return [
      {"upstream":"Input/resource availability","relationship":"may influence","downstream":"Throughput","test":"Check with time-aligned data"},
      {"upstream":"Throughput","relationship":"may influence","downstream":"Quality/defect rate","test":"Check trade-offs and confounders"},
      {"upstream":"System condition","relationship":"may influence","downstream":"Reliability/downtime","test":"Compare operational and maintenance history"},
      {"upstream":"Operating cost","relationship":"may constrain","downstream":"Optimization target","test":"Model cost-quality-safety trade-offs"},
      {"upstream":"Demand/environment","relationship":"may influence","downstream":"Performance target","test":"Separate external drivers from controllable variables"}
    ]

def recommend_actions(goal: str, parameters: list[dict]) -> list[str]:
    return [
      "Define the target outcome and a measurable baseline before optimizing.",
      "Separate controllable parameters from external factors and outcome metrics.",
      "Prioritize high-impact parameters with available data and feasible interventions.",
      "Test proposed dependencies with domain data; do not treat them as established causality.",
      "Use a controlled experiment or historical backtest before production deployment."
    ]

# MCP tools can be added here later: dataset search, standards lookup, unit conversion,
# simulation, SQL query, CSV profiling and report export. Avoid exposing arbitrary shell
# execution, unrestricted filesystem access or unauthenticated production databases.
