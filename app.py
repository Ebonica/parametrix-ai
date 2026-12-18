
import sys
import os
import tempfile
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr

from parametrix.graph import run_parametrix
from parametrix.report import create_report


def safe_cell(value):
    """Convert values to readable table content."""
    if value is None:
        return ""

    if isinstance(value, (list, dict)):
        return str(value)

    return str(value)


def format_checks(checks):
    """Convert validation checks into readable text."""
    if isinstance(checks, list):
        formatted = []

        for check in checks:
            if isinstance(check, dict):
                name = check.get(
                    "check",
                    check.get("name", "Validation check")
                )

                status = check.get(
                    "status",
                    check.get("result", "Not specified")
                )

                formatted.append(f"{name}: {status}")
            else:
                formatted.append(str(check))

        return "\n".join(formatted)

    if isinstance(checks, dict):
        return "\n".join(
            f"{key}: {value}"
            for key, value in checks.items()
        )

    return safe_cell(checks)


def parameter_rows(parameters):
    """Convert parameter dictionaries into table rows."""
    rows = []

    for parameter in parameters:
        if not isinstance(parameter, dict):
            continue

        rows.append([
            safe_cell(parameter.get("name")),
            safe_cell(parameter.get("definition")),
            safe_cell(parameter.get("unit")),
            safe_cell(parameter.get("type")),
            safe_cell(parameter.get("evidence_status")),
            safe_cell(parameter.get("industry_relevance")),
            safe_cell(parameter.get("relevance_score")),
        ])

    return rows


def validation_rows(validation):
    """Convert validation results into table rows."""
    rows = []

    for item in validation:
        if not isinstance(item, dict):
            continue

        rows.append([
            safe_cell(item.get("parameter")),
            safe_cell(item.get("definition")),
            safe_cell(item.get("unit")),
            format_checks(item.get("checks", [])),
            safe_cell(item.get("validation_status")),
        ])

    return rows


def dependency_rows(dependencies):
    """Convert dependency hypotheses into table rows."""
    rows = []

    for item in dependencies:
        if not isinstance(item, dict):
            continue

        upstream = item.get(
            "upstream",
            item.get("parameter_a", "")
        )

        downstream = item.get(
            "downstream",
            item.get("parameter_b", "")
        )

        rows.append([
            safe_cell(upstream),
            safe_cell(item.get("relationship")),
            safe_cell(downstream),
            safe_cell(
                item.get(
                    "hypothesis",
                    item.get("test", "")
                )
            ),
            safe_cell(item.get("evidence_status")),
            safe_cell(item.get("validation_method", "")),
        ])

    return rows


def analyze(industry, goal, context, focus, depth):

    if not industry or not industry.strip():
        return (
            "Please enter an industry or domain.",
            [],
            [],
            [],
            "",
            "",
            None,
        )

    if not goal or not goal.strip():
        return (
            "Please enter a goal or problem.",
            [],
            [],
            [],
            "",
            "",
            None,
        )

    try:
        result = run_parametrix(
            industry=industry.strip(),
            goal=goal.strip(),
            context=context or "",
            focus=focus or [
                "Technical",
                "Operational",
            ],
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

        summary = result.get(
            "summary",
            "PARAMETRIX workflow completed."
        )

        parameter_table = parameter_rows(parameters)
        validation_table = validation_rows(validation)
        dependency_table = dependency_rows(dependencies)

        recommendations_text = "\n".join(
            f"{index}. {item}"
            for index, item in enumerate(
                recommendations,
                start=1,
            )
        )

        risks_text = "\n".join(
            f"- {item}"
            for item in risks
        )

        return (
            summary,
            parameter_table,
            validation_table,
            dependency_table,
            recommendations_text,
            risks_text,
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

        return (
            error_message,
            [],
            [],
            [],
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

        Discover, organize, validate and analyze parameters
        across different industries and operational domains.
        """
    )

    gr.Markdown(
        """
        **Current Prototype:** LangGraph workflow + MCP tool layer
        + Python-based parameter intelligence.

        Outputs are candidate parameters and dependency hypotheses.
        Domain-specific evidence and expert validation are required.
        """
    )

    with gr.Row():

        with gr.Column(scale=1):

            gr.Markdown("### Analysis Input")

            industry = gr.Textbox(
                label="Industry / Domain",
                placeholder="Manufacturing, logistics, SaaS, energy...",
            )

            goal = gr.Textbox(
                label="Goal or Problem",
                lines=4,
                placeholder=(
                    "What are you trying to optimize, "
                    "understand or control?"
                ),
            )

            context = gr.Textbox(
                label="Additional Context",
                lines=3,
                placeholder=(
                    "Process details, constraints, "
                    "data sources or requirements."
                ),
            )

        with gr.Column(scale=1):

            gr.Markdown("### Analysis Configuration")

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
                value=[
                    "Technical",
                    "Operational",
                    "Quality",
                ],
                label="Focus Areas",
            )

            depth = gr.Radio(
                choices=[
                    "Quick",
                    "Standard",
                    "Detailed",
                ],
                value="Standard",
                label="Workflow Depth",
            )

            gr.Markdown(
                """
                **Workflow**

                Parameter Discovery

                → Validation

                → Dependency Mapping

                → Recommendations

                → Report Generation
                """
            )

    run = gr.Button(
        "Run PARAMETRIX Analysis",
        variant="primary",
        size="lg",
    )

    gr.Markdown("---")

    summary = gr.Markdown(
        "### Analysis Results\n\n"
        "Enter your domain and goal, then run the workflow."
    )

    with gr.Tab("Parameter Map"):

        gr.Markdown(
            "### Discovered Candidate Parameters\n\n"
            "Review parameter definitions, units, types "
            "and evidence status."
        )

        params = gr.Dataframe(
            headers=[
                "Parameter",
                "Definition",
                "Unit",
                "Type",
                "Evidence Status",
                "Industry Relevance",
                "Relevance Score",
            ],
            datatype=[
                "str",
                "str",
                "str",
                "str",
                "str",
                "str",
                "str",
            ],
            interactive=False,
            wrap=True,
            label="Parameter Inventory",
        )

    with gr.Tab("Validation Plan"):

        gr.Markdown(
            "### Parameter Validation\n\n"
            "Inspect available definitions, measurement units, "
            "validation checks and current status."
        )

        validation = gr.Dataframe(
            headers=[
                "Parameter",
                "Definition",
                "Unit",
                "Validation Checks",
                "Validation Status",
            ],
            datatype=[
                "str",
                "str",
                "str",
                "str",
                "str",
            ],
            interactive=False,
            wrap=True,
            label="Validation Results",
        )

    with gr.Tab("Dependency Map"):

        gr.Markdown(
            """
            ### Parameter Relationships

            These relationships are candidate dependency hypotheses.
            They must be verified using domain data or controlled tests
            before being treated as established causal relationships.
            """
        )

        dependencies = gr.Dataframe(
            headers=[
                "Upstream Parameter",
                "Relationship",
                "Downstream Parameter",
                "Hypothesis / Test",
                "Evidence Status",
                "Validation Method",
            ],
            datatype=[
                "str",
                "str",
                "str",
                "str",
                "str",
                "str",
            ],
            interactive=False,
            wrap=True,
            label="Dependency Analysis",
        )

    with gr.Tab("Recommendations"):

        gr.Markdown(
            "### Recommended Actions\n\n"
            "Review the actions generated from the analysis goal "
            "and discovered candidate parameters."
        )

        recommendations = gr.Textbox(
            label="Recommended Actions",
            lines=15,
            interactive=False,
        )

    with gr.Tab("Risks"):

        gr.Markdown(
            "### Risks and Limitations\n\n"
            "Review data limitations, assumptions, "
            "validation requirements and operational concerns."
        )

        risks = gr.Textbox(
            label="Risk Analysis",
            lines=12,
            interactive=False,
        )

    gr.Markdown("---")

    download = gr.File(
        label="Download Complete Markdown Report",
    )

    run.click(
        fn=analyze,
        inputs=[
            industry,
            goal,
            context,
            focus,
            depth,
        ],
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

        **Technical Architecture**

        Gradio Interface | LangGraph Orchestration |
        MCP Tool Layer | Python Analysis Functions

        **Implementation Note**

        This prototype does not currently use a trained LLM.
        Parameter discovery, validation and recommendation logic
        are implemented through Python tools and rules.
        """
    )


demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", "10000")),
    ssr_mode=False,
)

