
import sys
import os
import json
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr

from parametrix.graph import run_parametrix
from parametrix.report import create_report


def analyze(industry, goal, context, focus, depth):
    """
    Run PARAMETRIX workflow and return:
    summary, parameter_map, validation_plan,
    recommendations, risks, downloadable_report
    """

    if not industry or not industry.strip():
        return (
            "Please enter an industry or domain.",
            "[]",
            "[]",
            "",
            "",
            None
        )

    if not goal or not goal.strip():
        return (
            "Please enter a goal or problem to analyze.",
            "[]",
            "[]",
            "",
            "",
            None
        )

    try:
        # Execute LangGraph workflow
        result = run_parametrix(
            industry=industry.strip(),
            goal=goal.strip(),
            context=context or "",
            focus=focus or ["Technical", "Operational"],
            depth=depth or "Standard"
        )

        # Safely prepare output data
        parameters = result.get("parameters", [])
        validation = result.get("validation", [])
        recommendations = result.get("recommendations", [])
        risks = result.get("risks", [])

        summary = result.get(
            "summary",
            "PARAMETRIX workflow completed."
        )

        # Convert JSON outputs into formatted JSON strings
        parameter_json = json.dumps(
            parameters,
            indent=4,
            ensure_ascii=False,
            default=str
        )

        validation_json = json.dumps(
            validation,
            indent=4,
            ensure_ascii=False,
            default=str
        )

        # Prepare recommendation text
        if isinstance(recommendations, list):
            recommendation_text = "\n".join(
                str(item) for item in recommendations
            )
        else:
            recommendation_text = str(recommendations)

        # Prepare risk text
        if isinstance(risks, list):
            risk_text = "\n".join(
                str(item) for item in risks
            )
        else:
            risk_text = str(risks)

        # Generate report
        report_content = create_report(
            industry,
            goal,
            result
        )

        # Save report to a downloadable file
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".md",
            prefix="parametrix_report_",
            delete=False,
            encoding="utf-8"
        ) as report_file:

            report_file.write(report_content)
            report_path = report_file.name

        # Final workflow summary
        final_summary = f"""
## PARAMETRIX Workflow Completed

**Industry:** {industry}

**Goal:** {goal}

**Workflow depth:** {depth}

**Candidate parameters:** {len(parameters)}

**Validation checks:** {len(validation)}

**Relationship hypotheses:** {len(result.get("dependencies", []))}

{summary}
"""

        return (
            final_summary,
            parameter_json,
            validation_json,
            recommendation_text,
            risk_text,
            report_path
        )

    except Exception as e:

        error_message = f"""
## PARAMETRIX Workflow Failed

**Error:** {str(e)}

Please check the Render logs for the detailed traceback.
"""

        print("PARAMETRIX ERROR:")
        traceback.print_exc()

        return (
            error_message,
            "[]",
            "[]",
            "Workflow could not generate recommendations.",
            str(e),
            None
        )


# --------------------------------------------------
# PARAMETRIX GRADIO INTERFACE
# --------------------------------------------------

with gr.Blocks(
    title="PARAMETRIX AI — LangGraph + MCP",
    theme=gr.themes.Soft(primary_hue="blue")
) as demo:

    gr.Markdown(
        """
        # ⚙️ PARAMETRIX AI

        ### Industry Parameter Intelligence

        LangGraph workflow with a local MCP-compatible tool layer.
        """
    )

    gr.Markdown(
        """
        Discover important parameters, validate definitions,
        explore relationships, identify risks, and generate
        actionable recommendations for different industries.
        """
    )

    with gr.Row():

        with gr.Column():

            industry = gr.Textbox(
                label="Industry / Domain",
                placeholder="Manufacturing, logistics, SaaS, energy..."
            )

            goal = gr.Textbox(
                label="Goal or Problem",
                lines=4,
                placeholder="What are you trying to optimize, understand or control?"
            )

            context = gr.Textbox(
                label="Additional Context",
                lines=3,
                placeholder="Add process details, constraints, or relevant information."
            )

        with gr.Column():

            focus = gr.CheckboxGroup(
                choices=[
                    "Technical",
                    "Operational",
                    "Financial",
                    "Quality",
                    "Safety",
                    "Environmental",
                    "Customer",
                    "Compliance"
                ],
                value=[
                    "Technical",
                    "Operational",
                    "Quality"
                ],
                label="Focus Areas"
            )

            depth = gr.Radio(
                choices=[
                    "Quick",
                    "Standard",
                    "Detailed"
                ],
                value="Standard",
                label="Workflow Depth"
            )

            gr.Markdown(
                """
                ### LangGraph Workflow

                1. Parameter Discovery
                2. Domain Parameter Selection
                3. Validation
                4. Dependency Mapping
                5. Recommendations
                6. Report Generation
                """
            )

    run = gr.Button(
        "Run PARAMETRIX Workflow",
        variant="primary",
        size="lg"
    )

    summary = gr.Markdown(
        label="Workflow Summary"
    )

    with gr.Tab("Parameter Map"):

        gr.Markdown(
            "Candidate parameters identified for the selected domain."
        )

        params = gr.Code(
            label="Parameter Map JSON",
            language="json",
            lines=20
        )

    with gr.Tab("Validation Plan"):

        gr.Markdown(
            "Validation methods and checks for the identified parameters."
        )

        validation = gr.Code(
            label="Validation Plan JSON",
            language="json",
            lines=20
        )

    with gr.Tab("Recommendations"):

        recommendations = gr.Textbox(
            label="Actionable Recommendations",
            lines=12,
            interactive=False
        )

    with gr.Tab("Risks"):

        risks = gr.Textbox(
            label="Risk Analysis",
            lines=10,
            interactive=False
        )

    download = gr.File(
        label="Download PARAMETRIX Report"
    )

    run.click(
        fn=analyze,
        inputs=[
            industry,
            goal,
            context,
            focus,
            depth
        ],
        outputs=[
            summary,
            params,
            validation,
            recommendations,
            risks,
            download
        ]
    )

    gr.Markdown(
        """
        ---

        **Implementation Note**

        PARAMETRIX uses LangGraph to orchestrate Python-based
        analysis nodes and an MCP-compatible local tool layer.

        This prototype does not use a trained LLM or an external
        LLM API. Remote MCP servers and a custom Transformer model
        can be integrated in future development.
        """
    )


# --------------------------------------------------
# APPLICATION STARTUP
# --------------------------------------------------

demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", "10000")),
    ssr_mode=False
)
