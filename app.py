import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr
import os
from parametrix.graph import run_parametrix
from parametrix.report import create_report
import tempfile

def analyze(industry, goal, context, focus, depth):
    if not industry or not goal:
        return "Please enter an industry and a goal.", {}, {}, "", "", None
    result=run_parametrix(industry,goal,context or "",focus or ["Technical","Operational"],depth)
    report=create_report(industry,goal,result)
    f=tempfile.NamedTemporaryFile(mode="w",suffix=".md",prefix="parametrix_",delete=False,encoding="utf-8")
    f.write(report); f.close()
    return result["summary"], result["parameters"], result["validation"], "\n".join(result["recommendations"]), "\n".join(result["risks"]), f.name

with gr.Blocks(title="PARAMETRIX AI — LangGraph + MCP",theme=gr.themes.Soft(primary_hue="blue")) as demo:
    gr.Markdown("# ⚙️ PARAMETRIX AI\n### Industry Parameter Intelligence | LangGraph workflow + MCP tool layer")
    gr.Markdown("Domain-independent parameter discovery, validation, dependency analysis and recommendations. No external LLM API is configured.")
    with gr.Row():
        with gr.Column():
            industry=gr.Textbox(label="Industry / domain",placeholder="Manufacturing, logistics, SaaS, energy...")
            goal=gr.Textbox(label="Goal or problem",lines=4,placeholder="What are you trying to optimize, understand or control?")
            context=gr.Textbox(label="Additional context",lines=3)
        with gr.Column():
            focus=gr.CheckboxGroup(["Technical","Operational","Financial","Quality","Safety","Environmental","Customer","Compliance"],value=["Technical","Operational","Quality"],label="Focus areas")
            depth=gr.Radio(["Quick","Standard","Detailed"],value="Standard",label="Workflow depth")
            gr.Markdown("**LangGraph workflow**\nDiscovery → Domain parameters → Validation → Dependency mapping → Recommendations → Report")
    run=gr.Button("Run PARAMETRIX workflow",variant="primary")
    summary=gr.Markdown()
    with gr.Tab("Parameter map"): params=gr.JSON()
    with gr.Tab("Validation plan"): validation=gr.JSON()
    with gr.Tab("Recommendations"): recommendations=gr.Textbox(lines=8)
    with gr.Tab("Risks"): risks=gr.Textbox(lines=6)
    download=gr.File(label="Download report")
    run.click(analyze,[industry,goal,context,focus,depth],[summary,params,validation,recommendations,risks,download])
    gr.Markdown("---\n**Implementation note:** This Space uses LangGraph to orchestrate transparent Python analysis nodes and an MCP-compatible local tool layer. It is not a trained LLM. MCP tools are local in this demo; remote MCP servers can be connected later with appropriate deployment/security configuration.")

demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "10000")), ssr_mode=False)
