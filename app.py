
import sys
import os
import tempfile
import traceback
import json
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gradio as gr
import pandas as pd

from parametrix.graph import run_parametrix
from parametrix.report import create_report


# =========================================================
# TABLE CONFIGURATION
# =========================================================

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


# =========================================================
# GENERAL NORMALIZATION
# =========================================================

def safe_cell(value: Any) -> str:
    """Convert a value into safe, readable table text."""

    if value is None:
        return ""

    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


def normalize_records(value: Any) -> list:
    """
    Normalize MCP outputs into a list of dictionaries.

    Supports:
    1. List of dictionaries
    2. JSON string containing a list
    3. Dictionary containing headers and data
    4. Dictionary containing parameters/results/data
    5. List of row lists
    """

    if value is None:
        return []

    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return [
                {"Result": line.strip()}
                for line in value.splitlines()
                if line.strip()
        ]

    if isinstance(value, dict):

        # Gradio/table-style wrapper:
        # {"headers": [...], "data": [[...], [...]]}

        if "headers" in value and "data" in value:

            headers = value.get("headers", [])
            data = value.get("data", [])

            if isinstance(headers, list) and isinstance(data, list):

                records = []

                for row in data:

                    if isinstance(row, dict):
                        records.append(row)

                    elif isinstance(row, list):
                        records.append({
                            headers[index]: row[index]
                            for index in range(
                                min(len(headers), len(row))
                            )
                        })

                return records

        # Common MCP wrapper formats

        for key in (
            "parameters",
            "validation",
            "dependencies",
            "recommendations",
            "results",
            "data",
            "items",
            "records",
        ):

            if key in value:
                return normalize_records(value[key])

        return [value]

    if isinstance(value, list):

        records = []

        for item in value:

            if isinstance(item, dict):
                records.append(item)

            elif isinstance(item, list):
                records.append({
                    f"Column {index + 1}": cell
                    for index, cell in enumerate(item)
                })

            else:
                records.append({"Result": item})

        return records

    return [{"Result": value}]


def get_field(record: dict, *names) -> Any:
    """
    Get a field using case-insensitive key matching.
    """

    if not isinstance(record, dict):
        return ""

    normalized = {
        str(key).strip().lower().replace("_", " "): value
        for key, value in record.items()
    }

    for name in names:

        key = name.strip().lower().replace("_", " ")

        if key in normalized:
            return normalized[key]

    return ""


# =========================================================
# VALIDATION CHECK FORMATTING
# =========================================================

def checks_to_text(checks: Any) -> str:

    if isinstance(checks, list):

        output = []

        for check in checks:

            if isinstance(check, dict):

                name = get_field(
                    check,
                    "check",
                    "name",
                    "validation",
                )

                status = get_field(
                    check,
                    "status",
                    "result",
                    "outcome",
                )

                output.append(
                    f"{safe_cell(name)}: {safe_cell(status)}"
                )

            else:
                output.append(str(check))

        return "\n".join(output)

    if isinstance(checks, dict):

        return "\n".join(
            f"{key}: {safe_cell(value)}"
            for key, value in checks.items()
        )

    return safe_cell(checks)


# =========================================================
# PARAMETER DATAFRAME
# =========================================================

def make_parameter_dataframe(parameters: Any) -> pd.DataFrame:
    """Build the parameter table without silently hiding bad metadata.

    Logs source records and mapped rows so Render logs reveal whether a bad
    record enters before or during UI conversion. Identical duplicates are
    collapsed; conflicting records with the same name raise an error.
    """
    records = normalize_records(parameters)
    print("\n========== APP: PARAMETER RECORDS BEFORE TABLE MAPPING ==========")
    print(json.dumps(records, indent=2, ensure_ascii=False, default=str))

    rows = []
    seen = {}
    required_fields = ("name", "definition", "unit", "type")

    for index, parameter in enumerate(records):
        if not isinstance(parameter, dict):
            raise TypeError(f"Parameter record {index} is not a dictionary: {parameter!r}")

        name = safe_cell(get_field(parameter, "name", "parameter")).strip()
        definition = safe_cell(get_field(parameter, "definition", "description")).strip()
        unit = safe_cell(get_field(parameter, "unit", "measurement unit")).strip()
        parameter_type = safe_cell(get_field(parameter, "type", "category")).strip()

        values = {
            "name": name,
            "definition": definition,
            "unit": unit,
            "type": parameter_type,
        }
        missing = [field for field in required_fields if not values[field]]
        if missing:
            raise ValueError(
                f"Parameter record {index} ('{name or 'unnamed'}') has empty required fields: "
                f"{', '.join(missing)}. Raw record: {parameter!r}"
            )

        key = " ".join(name.casefold().split())
        if key in seen:
            previous = seen[key]
            conflicts = [
                field for field in ("definition", "unit", "type")
                if previous[field] != values[field]
            ]
            if conflicts:
                raise ValueError(
                    f"Conflicting duplicate parameter '{name}' detected in app.py. "
                    f"Different fields: {conflicts}. First record={previous}; "
                    f"current record={values}. See Render logs for raw records."
                )
            print(f"APP TABLE: skipping identical duplicate record for '{name}'")
            continue

        seen[key] = values
        rows.append({
            "Parameter": name,
            "Definition": definition,
            "Unit": unit,
            "Type": parameter_type,
            "Evidence Status": safe_cell(
                get_field(parameter, "evidence_status", "evidence status")
            ),
            "Industry Relevance": safe_cell(
                get_field(parameter, "industry_relevance", "relevance")
            ),
            "Relevance Score": safe_cell(
                get_field(parameter, "relevance_score", "score")
            ),
        })

    dataframe = pd.DataFrame(rows, columns=PARAMETER_COLUMNS)
    print("========== APP: TABLE ROWS AFTER MAPPING ==========")
    print(dataframe.to_string(index=False))
    print("==================================================\n")
    return dataframe


# =========================================================
# VALIDATION DATAFRAME
# =========================================================

def make_validation_dataframe(validation: Any) -> pd.DataFrame:

    records = normalize_records(validation)

    rows = []

    for item in records:

        rows.append({
            "Parameter": safe_cell(
                get_field(item, "parameter", "name")
            ),
            "Definition": safe_cell(
                get_field(item, "definition", "measurement plan")
            ),
            "Unit": safe_cell(
                get_field(item, "unit")
            ),
            "Validation Checks": checks_to_text(
                get_field(item, "checks", "validation checks")
            ),
            "Validation Status": safe_cell(
                get_field(item, "validation_status", "status")
            ),
        })

    return pd.DataFrame(
        rows,
        columns=VALIDATION_COLUMNS,
    )


# =========================================================
# DEPENDENCY DATAFRAME
# =========================================================

def make_dependency_dataframe(dependencies: Any) -> pd.DataFrame:

    records = normalize_records(dependencies)

    rows = []

    for item in records:

        rows.append({
            "Upstream Parameter": safe_cell(
                get_field(item, "upstream", "parameter_a", "source")
            ),
            "Relationship": safe_cell(
                get_field(item, "relationship", "relation")
            ),
            "Downstream Parameter": safe_cell(
                get_field(item, "downstream", "parameter_b", "target")
            ),
            "Hypothesis / Test": safe_cell(
                get_field(item, "hypothesis", "test", "description")
            ),
            "Evidence Status": safe_cell(
                get_field(item, "evidence_status", "evidence")
            ),
            "Validation Method": safe_cell(
                get_field(item, "validation_method", "method")
            ),
        })

    return pd.DataFrame(
        rows,
        columns=DEPENDENCY_COLUMNS,
    )


# =========================================================
# RECOMMENDATION FORMATTING
# =========================================================

def format_recommendations(recommendations: Any) -> str:

    records = normalize_records(recommendations)

    items = []

    for item in records:

        if isinstance(item, dict):

            text = get_field(
                item,
                "recommendation",
                "action",
                "result",
                "text",
            )

            if not text:
                text = safe_cell(item)

        else:
            text = safe_cell(item)

        if text:
            items.append(text)

    return "\n".join(
        f"{index}. {item}"
        for index, item in enumerate(items, start=1)
    )


def format_risks(risks: Any) -> str:

    records = normalize_records(risks)

    items = []

    for item in records:

        if isinstance(item, dict):
            text = get_field(
                item,
                "risk",
                "description",
                "limitation",
                "result",
            )

            if not text:
                text = safe_cell(item)

        else:
            text = safe_cell(item)

        if text:
            items.append(text)

    return "\n".join(
        f"- {item}"
        for item in items
    )


# =========================================================
# MAIN ANALYSIS
# =========================================================

def analyze(industry, goal, context, focus, depth):

    empty_parameters = pd.DataFrame(
        columns=PARAMETER_COLUMNS
    )

    empty_validation = pd.DataFrame(
        columns=VALIDATION_COLUMNS
    )

    empty_dependencies = pd.DataFrame(
        columns=DEPENDENCY_COLUMNS
    )

    if not industry or not industry.strip():

        return (
            "Please enter an industry or domain.",
            empty_parameters,
            empty_validation,
            empty_dependencies,
            "",
            "",
            None,
        )

    if not goal or not goal.strip():

        return (
            "Please enter a goal or problem.",
            empty_parameters,
            empty_validation,
            empty_dependencies,
            "",
            "",
            None,
        )

    try:

        print("=" * 60)
        print("PARAMETRIX ANALYSIS STARTED")
        print("Industry:", industry)
        print("Goal:", goal)
        print("Depth:", depth)
        print("=" * 60)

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

        if not isinstance(result, dict):

            raise TypeError(
                "run_parametrix must return a dictionary. "
                f"Received {type(result).__name__}."
            )

        parameters = result.get(
            "parameters",
            [],
        )

        validation_data = result.get(
            "validation",
            [],
        )

        dependencies_data = result.get(
            "dependencies",
            [],
        )

        recommendations_data = result.get(
            "recommendations",
            [],
        )

        risks_data = result.get(
            "risks",
            [],
        )

        print("PARAMETER COUNT:", len(normalize_records(parameters)))
        print("VALIDATION COUNT:", len(normalize_records(validation_data)))
        print("DEPENDENCY COUNT:", len(normalize_records(dependencies_data)))

        print("\n========== APP: PARAMETERS FROM run_parametrix ==========")
        print(json.dumps(parameters, indent=2, ensure_ascii=False, default=str))
        print("========================================================\n")

        parameter_table = make_parameter_dataframe(parameters)

        validation_table = make_validation_dataframe(
            validation_data
        )

        dependency_table = make_dependency_dataframe(
            dependencies_data
        )

        recommendations_text = format_recommendations(
            recommendations_data
        )

        risks_text = format_risks(
            risks_data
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

        summary = result.get(
            "summary",
            "PARAMETRIX workflow completed.",
        )

        print("PARAMETRIX ANALYSIS COMPLETED")
        print("=" * 60)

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
            empty_parameters,
            empty_validation,
            empty_dependencies,
            "",
            "",
            None,
        )


# =========================================================
# GRADIO USER INTERFACE
# =========================================================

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
        **Current Prototype:** Gradio + LangGraph + MCP + Python.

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
                placeholder="What are you trying to optimize, understand or control?",
            )

            context = gr.Textbox(
                label="Additional Context",
                lines=3,
                placeholder="Process details, constraints, data sources or requirements.",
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

                Discovery → Validation → Dependency Mapping
                → Recommendations → Report
                """
            )

    run = gr.Button(
        "Run PARAMETRIX Workflow",
        variant="primary",
        size="lg",
    )

    gr.Markdown("---")

    summary = gr.Markdown(
        "### Analysis Results\n\n"
        "Enter a domain and goal, then run the workflow."
    )

    with gr.Tab("Parameter Map"):

        gr.Markdown(
            """
            ### Candidate Parameters

            Review the discovered parameters, definitions,
            measurement units and evidence status.
            """
        )

        params = gr.Dataframe(
            headers=PARAMETER_COLUMNS,
            datatype=["str"] * len(PARAMETER_COLUMNS),
            interactive=False,
            wrap=True,
            label="Parameter Inventory",
        )

    with gr.Tab("Validation Plan"):

        gr.Markdown(
            """
            ### Parameter Validation

            Review available validation checks and
            the current validation status.
            """
        )

        validation = gr.Dataframe(
            headers=VALIDATION_COLUMNS,
            datatype=["str"] * len(VALIDATION_COLUMNS),
            interactive=False,
            wrap=True,
            label="Validation Results",
        )

    with gr.Tab("Dependency Map"):

        gr.Markdown(
            """
            ### Parameter Relationships

            These relationships are candidate hypotheses.
            They must be verified using domain data or controlled tests
            before being treated as established causal relationships.
            """
        )

        dependencies = gr.Dataframe(
            headers=DEPENDENCY_COLUMNS,
            datatype=["str"] * len(DEPENDENCY_COLUMNS),
            interactive=False,
            wrap=True,
            label="Dependency Analysis",
        )

    with gr.Tab("Recommendations"):

        gr.Markdown(
            """
            ### Recommended Actions

            Review the generated recommendations
            for the selected analysis goal.
            """
        )

        recommendations = gr.Textbox(
            label="Recommended Actions",
            lines=15,
            interactive=False,
        )

    with gr.Tab("Risks"):

        gr.Markdown(
            """
            ### Risks and Limitations

            Review assumptions, evidence gaps,
            validation requirements and operational concerns.
            """
        )

        risks = gr.Textbox(
            label="Risks and Limitations",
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
        Parameter discovery, validation and recommendations
        are implemented through Python tools and rules.
        """
    )


demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", "10000")),
    ssr_mode=False,
)
