
from typing import Any


def safe_text(value: Any) -> str:
    """Convert values into safe Markdown table text."""
    if value is None:
        return ""

    text = str(value)
    return text.replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def create_report(industry: str, goal: str, result: dict) -> str:
    parameters = result.get("parameters", [])
    validation = result.get("validation", [])
    dependencies = result.get("dependencies", [])
    recommendations = result.get("recommendations", [])
    risks = result.get("risks", [])

    lines = [
        "# PARAMETRIX AI Report",
        "",
        f"**Industry / Domain:** {safe_text(industry)}",
        f"**Goal:** {safe_text(goal)}",
        "",
        "## Summary",
        safe_text(result.get("summary", "")),
        "",
        "## Candidate Parameters",
        "| Name | Definition | Unit | Type | Evidence |",
        "|---|---|---|---|---|",
    ]

    for p in parameters:
        lines.append(
            f"| {safe_text(p.get('name'))} "
            f"| {safe_text(p.get('definition'))} "
            f"| {safe_text(p.get('unit'))} "
            f"| {safe_text(p.get('type'))} "
            f"| {safe_text(p.get('evidence_status'))} |"
        )

    lines.extend([
        "",
        "## Validation Plan",
        "| Parameter | Measurement Plan | Validation Checks | Status |",
        "|---|---|---|---|",
    ])

    for v in validation:
        checks = v.get("checks", [])

        if isinstance(checks, list):
            check_text = "; ".join(
                c.get("check", "") + ": " + str(c.get("status", ""))
                for c in checks if isinstance(c, dict)
            )
        else:
            check_text = str(checks)

        lines.append(
            f"| {safe_text(v.get('parameter'))} "
            f"| {safe_text(v.get('measurement_plan', v.get('definition', '')))} "
            f"| {safe_text(check_text)} "
            f"| {safe_text(v.get('validation_status'))} |"
        )

    lines.extend([
        "",
        "## Dependency Hypotheses",
        "| Upstream | Relationship | Downstream | Hypothesis | Evidence | Test |",
        "|---|---|---|---|---|---|",
    ])

    for d in dependencies:
        upstream = d.get("upstream", d.get("parameter_a", ""))
        downstream = d.get("downstream", d.get("parameter_b", ""))

        lines.append(
            f"| {safe_text(upstream)} "
            f"| {safe_text(d.get('relationship'))} "
            f"| {safe_text(downstream)} "
            f"| {safe_text(d.get('hypothesis', d.get('test', '')))} "
            f"| {safe_text(d.get('evidence_status'))} "
            f"| {safe_text(d.get('validation_method', ''))} |"
        )

    lines.extend(["", "## Recommendations"])

    for item in recommendations:
        lines.append("- " + safe_text(item))

    lines.extend(["", "## Risks and Limitations"])

    for item in risks:
        lines.append("- " + safe_text(item))

    lines.extend([
        "",
        "---",
        "## Important Notice",
        "PARAMETRIX generates candidate parameters and relationship hypotheses.",
        "These outputs require verification using domain-specific data,",
        "expert knowledge, applicable regulations, and controlled testing.",
        "This prototype does not establish causality or guarantee optimization.",
    ])

    return "\n".join(lines)
