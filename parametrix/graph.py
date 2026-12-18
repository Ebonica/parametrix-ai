from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from .tools import discover_parameters, validate_parameter_definitions, map_dependencies, recommend_actions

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
    return {"parameters":discover_parameters(state["industry"],state["focus"],state["depth"])}

def validation_node(state: State):
    return {"validation":validate_parameter_definitions(state["parameters"])}

def dependency_node(state: State):
    return {"dependencies":map_dependencies()}

def recommendation_node(state: State):
    return {"recommendations":recommend_actions(state["goal"],state["parameters"]),
            "risks":["Parameter set is generic and not backed by live domain-specific research in this demo.",
                     "Relationships are hypotheses, not causal proof.",
                     "Check local regulatory limits, units, safety requirements and expert guidance."]}

def report_node(state: State):
    return {"summary":f"PARAMETRIX workflow completed for {state['industry']}. Goal: {state['goal']}. Produced {len(state['parameters'])} candidate parameters, {len(state['validation'])} validation checks and {len(state['dependencies'])} relationship hypotheses."}

def build_graph():
    g=StateGraph(State)
    g.add_node("discovery",discovery_node)
    g.add_node("validation",validation_node)
    g.add_node("dependency_map",dependency_node)
    g.add_node("recommendations",recommendation_node)
    g.add_node("report",report_node)
    g.add_edge(START,"discovery")
    g.add_edge("discovery","validation")
    g.add_edge("validation","dependency_map")
    g.add_edge("dependency_map","recommendations")
    g.add_edge("recommendations","report")
    g.add_edge("report",END)
    return g.compile()

_graph=build_graph()
def run_parametrix(industry,goal,context="",focus=None,depth="Standard"):
    return _graph.invoke({"industry":industry,"goal":goal,"context":context,"focus":focus or ["Technical","Operational"],"depth":depth})
