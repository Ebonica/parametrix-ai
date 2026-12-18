
import sys
import os
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr

from parametrix.graph import run_parametrix
from parametrix.report import create_report


def analyze(industry, goal, context, focus, depth):
    if not industry or not industry.strip():
        return "Please enter an industry or domain.", [], [], "", "", None

    if not goal or not goal.strip():
        return "Please enter a goal or problem.", [], [], "", "", None

    try:
        result = run_parametrix(
            industry=industry.strip(),
            goal=goal.strip(),
            context=context or "",
            focus=focus or ["Technical", "Operational"],
            depth=depth or "Standard",
        )

        report = create_report(
            industry.strip(),
            goal.strip(),
            result,
        )

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".md",
            prefix="parametrix_",
            delete=False,
            encoding="utf-8",
        ) as file:
            file.write(report)
            report_path = file.name

        return (
            result.get("summary", "Workflow completed."),
            result.get("parameters", []),
            result.get("validation", []),
            "\n".join(result.get("recommendations", [])),
            "\n".join(result.get("risks", [])),
            report_path,
        )

    except Exception as exc:
        traceback.print_exc()

        error_message = (
            "## PARAMETRIX Workflow Error\n\n"
            f"**Error:** `{type(exc).__name__}`\n\n"
            f"**Details:** {str(exc)}\n\n"
            "Please check the Render logs for the complete traceback."
        )

        return error_message, [], [], "", "", None


with gr.Blocks(
    title="PARAMETRIX AI — LangGraph + MCP",
    theme=gr.themes.Soft(primary_hue="blue"),
) as demo:

    gr.Markdown(
        "# ⚙️ PARAMETRIX AI\n"
        "### Industry Parameter Intelligence | LangGraph Workflow + MCP Tool Layer"
    )

    gr.Markdown(
        "Domain-independent parameter discovery, validation, "
        "dependency analysis and recommendations. "
        "This prototype does not use a trained LLM or external LLM API."
    )

    with gr.Row():
        with gr.Column():
            industry = gr.Textbox(
                label="Industry / Domain",
                placeholder="Manufacturing, logistics, SaaS, energy...",
            )

            goal = gr.Textbox(
                label="Goal or Problem",
                lines=4,
                placeholder="What are you trying to optimize, understand or control?",
            )

            context = gr.Textbox(
                label="Additional Context",
                lines=3,
                placeholder="Add process details, constraints, data sources or requirements.",
            )

        with gr.Column():
            focus = gr.CheckboxGroup(
                [
                    "Technical",
                    "Operational",
                    "Financial",
                    "Quality",
                    "Safety",
                    "Environmental",
                    "Customer",
                    "Compliance",
                ],
                value=["Technical", "Operational", "Quality"],
                label="Focus Areas",
            )

            depth = gr.Radio(
                ["Quick", "Standard", "Detailed"],
                value="Standard",
                label="Workflow Depth",
            )

            gr.Markdown(
                "**LangGraph Workflow**\n\n"
                "Discovery → Parameter Selection → Validation → "
                "Dependency Mapping → Recommendations → Report"
            )

    run = gr.Button(
        "Run PARAMETRIX Workflow",
        variant="primary",
    )

    summary = gr.Markdown()

    with gr.Tab("Parameter Map"):
        params = gr.JSON(label="Candidate Parameters")

    with gr.Tab("Validation Plan"):
        validation = gr.JSON(label="Validation Checks")

    with gr.Tab("Recommendations"):
        recommendations = gr.Textbox(
            label="Recommended Actions",
            lines=10,
        )

    with gr.Tab("Risks"):
        risks = gr.Textbox(
            label="Risks and Limitations",
            lines=8,
        )

    download = gr.File(label="Download Markdown Report")

    run.click(
        fn=analyze,
        inputs=[industry, goal, context, focus, depth],
        outputs=[
            summary,
            params,
            validation,
            recommendations,
            risks,
            download,
        ],
    )

    gr.Markdown(
        "---\n"
        "**Implementation Note:** LangGraph orchestrates transparent "
        "Python analysis nodes and an MCP-compatible local tool layer. "
        "This is not a trained LLM. The local tools can be extended "
        "to connect remote MCP servers with appropriate security configuration."
    )


demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", "10000")),
    ssr_mode=False,
)
