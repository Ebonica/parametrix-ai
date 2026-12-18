
import sys
import os
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr
import pandas as pd

from parametrix.graph import run_parametrix
from parametrix.report import create_report


PARAMETER_COLUMNS = [
    "Parameter",
    "Definition",
    "Unit",
    "Type",
    "Evidence Status",
    "Industry Relevance",
    "Relevance Score",
]

VALIDATION_COLUMNS = [
    "Parameter",
    "Definition",
    "Unit",
    "Validation Checks",
    "Validation Status",
]

DEPENDENCY_COLUMNS = [
    "Upstream Parameter",
    "Relationship",
    "Downstream Parameter",
    "Hypothesis / Test",
    "Evidence Status",
    "Validation Method",
]


def safe_cell(value):
    if value is None:
        return ""

    if isinstance(value, (list, dict)):
        return str(value)

    return str(value)


def checks_to_text(checks):
    if isinstance(checks, list):
        output = []

        for check in checks:
            if isinstance(check, dict):
                name = check.get(
                    "check",
                    check.get("name", "Check")
                )

                status = check.get(
                    "status",
                    check.get("result", "Not specified")
                )

                output.append(f"{name}: {status}")

            else:
                output.append(str(check))

        return "\n".join(output)

    if isinstance(checks, dict):
        return "\n".join(
            f"{key}: {value}"
            for key, value in checks.items()
        )

    return safe_cell(checks)


def make_parameter_dataframe(parameters):
    rows = []

    for p in parameters:
        if not isinstance(p, dict):
            continue

        rows.append({
            "Parameter": safe_cell(p.get("name")),
            "Definition": safe_cell(p.get("definition")),
            "Unit": safe_cell(p.get("unit")),
            "Type": safe_cell(p.get("type")),
            "Evidence Status": safe_cell(p.get("evidence_status")),
            "Industry Relevance": safe_cell(p.get("industry_relevance")),
            "Relevance Score": safe_cell(p.get("relevance_score")),
        })

    return pd.DataFrame(rows, columns=PARAMETER_COLUMNS)


def make_validation_dataframe(validation):
    rows = []

    for v in validation:
        if not isinstance(v, dict):
            continue

        rows.append({
            "Parameter": safe_cell(v.get("parameter")),
            "Definition": safe_cell(v.get("definition")),
            "Unit": safe_cell(v.get("unit")),
            "Validation Checks": checks_to_text(v.get("checks", [])),
            "Validation Status": safe_cell(v.get("validation_status")),
        })

    return pd.DataFrame(rows, columns=VALIDATION_COLUMNS)


def make_dependency_dataframe(dependencies):
    rows = []

    for d in dependencies:
        if not isinstance(d, dict):
            continue

        rows.append({
            "Upstream Parameter": safe_cell(
                d.get("upstream", d.get("parameter_a", ""))
            ),
            "Relationship": safe_cell(d.get("relationship")),
            "Downstream Parameter": safe_cell(
                d.get("downstream", d.get("parameter_b", ""))
            ),
            "Hypothesis / Test": safe_cell(
                d.get("hypothesis", d.get("test", ""))
            ),
            "Evidence Status": safe_cell(d.get("evidence_status")),
            "Validation Method": safe_cell(d.get("validation_method", "")),
        })

    return pd.DataFrame(rows, columns=DEPENDENCY_COLUMNS)


def analyze(industry, goal, context, focus, depth):

    if not industry or not industry.strip():
        return (
            "Please enter an industry or domain.",
            pd.DataFrame(columns=PARAMETER_COLUMNS),
            pd.DataFrame(columns=VALIDATION_COLUMNS),
            pd.DataFrame(columns=DEPENDENCY_COLUMNS),
            "",
            "",
            None,
        )

    if not goal or not goal.strip():
        return (
            "Please enter a goal or problem.",
            pd.DataFrame(columns=PARAMETER_COLUMNS),
            pd.DataFrame(columns=VALIDATION_COLUMNS),
            pd.DataFrame(columns=DEPENDENCY_COLUMNS),
            "",
            "",
            None,
        )

    try:
        result = run_parametrix(
            industry=industry.strip(),
            goal=goal.strip(),
            context=context or "",
            focus=focus or ["Technical", "Operational"],
            depth=depth or "Standard",
        )

        parameters = result.get("parameters", [])
        validation = result.get("validation", [])
        dependencies = result.get("dependencies", [])
        recommendations = result.get("recommendations", [])
        risks = result.get("risks", [])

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
            result.get("summary", "PARAMETRIX workflow completed."),
            make_parameter_dataframe(parameters),
            make_validation_dataframe(validation),
            make_dependency_dataframe(dependencies),
            "\n".join(
                f"{i}. {item}"
                for i, item in enumerate(recommendations, 1)
            ),
            "\n".join(f"- {item}" for item in risks),
            report_path,
        )

    except Exception as exc:
        traceback.print_exc()

        return (
            f"## PARAMETRIX Workflow Error\n\n"
            f"**Error:** `{type(exc).__name__}`\n\n"
            f"**Details:** {str(exc)}\n\n"
            "Please check Render logs.",
            pd.DataFrame(columns=PARAMETER_COLUMNS),
            pd.DataFrame(columns=VALIDATION_COLUMNS),
            pd.DataFrame(columns=DEPENDENCY_COLUMNS),
            "",
            "",
            None,
        )


with gr.Blocks(
    title="PARAMETRIX AI — Parameter Intelligence",
    theme=gr.themes.Soft(
        primary_hue="blue",
        neutral_hue="slate",
    ),
) as demo:

    gr.Markdown(
        """
        # ⚙️ PARAMETRIX AI

        ### Industry Parameter Intelligence Platform

        Discover, validate and analyze parameters across industries.
        """
    )

    gr.Markdown(
        """
        **Prototype Architecture:** Gradio + LangGraph + MCP + Python.

        Outputs are candidate parameters and dependency hypotheses.
        Domain-specific evidence and expert validation are required.
        """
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
                placeholder="What are you trying to optimize or understand?",
            )

            context = gr.Textbox(
                label="Additional Context",
                lines=3,
                placeholder="Process details, constraints or requirements.",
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
                    "Compliance",
                ],
                value=["Technical", "Operational", "Quality"],
                label="Focus Areas",
            )

            depth = gr.Radio(
                choices=["Quick", "Standard", "Detailed"],
                value="Standard",
                label="Workflow Depth",
            )

            gr.Markdown(
                """
                **Workflow**

                Discovery → Validation → Dependency Mapping
                → Recommendations → Report
                """
            )

    run = gr.Button(
        "Run PARAMETRIX Workflow",
        variant="primary",
        size="lg",
    )

    summary = gr.Markdown()

    with gr.Tab("Parameter Map"):

        params = gr.Dataframe(
            headers=PARAMETER_COLUMNS,
            datatype=["str"] * len(PARAMETER_COLUMNS),
            interactive=False,
            wrap=True,
            label="Candidate Parameters",
        )

    with gr.Tab("Validation Plan"):

        validation = gr.Dataframe(
            headers=VALIDATION_COLUMNS,
            datatype=["str"] * len(VALIDATION_COLUMNS),
            interactive=False,
            wrap=True,
            label="Validation Results",
        )

    with gr.Tab("Dependency Map"):

        gr.Markdown(
            "Relationships are hypotheses until verified with domain data."
        )

        dependencies = gr.Dataframe(
            headers=DEPENDENCY_COLUMNS,
            datatype=["str"] * len(DEPENDENCY_COLUMNS),
            interactive=False,
            wrap=True,
            label="Dependency Analysis",
        )

    with gr.Tab("Recommendations"):

        recommendations = gr.Textbox(
            label="Recommended Actions",
            lines=15,
            interactive=False,
        )

    with gr.Tab("Risks"):

        risks = gr.Textbox(
            label="Risks and Limitations",
            lines=12,
            interactive=False,
        )

    download = gr.File(
        label="Download Markdown Report"
    )

    run.click(
        fn=analyze,
        inputs=[industry, goal, context, focus, depth],
        outputs=[
            summary,
            params,
            validation,
            dependencies,
            recommendations,
            risks,
            download,
        ],
    )

    gr.Markdown(
        """
        ---

        **Implementation Note:** This prototype uses Python tools
        and LangGraph orchestration. It does not yet use a trained LLM.
        """
    )


demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", "10000")),
    ssr_mode=False,
)

