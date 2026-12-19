 
import re
from typing import Any


# ============================================================
# PARAMETRIX AI — INDUSTRY-AWARE PARAMETER DISCOVERY ENGINE
# Version 2.0
#
# Compatible with:
#   LangGraph
#   MCP
#   Existing Gradio application
#
# This is a rule-based candidate discovery engine.
# It does not use a trained LLM or claim verified domain facts.
# ============================================================


# ------------------------------------------------------------
# PARAMETER KNOWLEDGE LIBRARY
# ------------------------------------------------------------

PARAMETER_LIBRARY: list[dict[str, Any]] = [

    # ==================== GENERAL OPERATIONAL ====================

    {
        "name": "Processing Time",
        "definition": "Time required to complete a defined processing operation.",
        "unit": "seconds or minutes",
        "type": "Process Parameter",
        "focus": ["Operational", "Technical"],
        "industries": ["manufacturing", "pharmaceutical", "food", "chemical"],
        "keywords": ["time", "speed", "cycle", "process", "throughput"],
        "selection_reason": "Measures the duration of an operational process."
    },
    {
        "name": "Operating Speed",
        "definition": "Rate at which a machine, system, or process performs its operation.",
        "unit": "units/hour",
        "type": "Process Parameter",
        "focus": ["Operational", "Technical"],
        "industries": ["manufacturing", "pharmaceutical", "logistics", "transport"],
        "keywords": ["speed", "production", "throughput", "capacity"],
        "selection_reason": "Measures the operational rate of a process."
    },
    {
        "name": "Throughput",
        "definition": "Quantity of completed outputs produced or processed per unit time.",
        "unit": "units/hour",
        "type": "Operational KPI",
        "focus": ["Operational", "Financial"],
        "industries": ["manufacturing", "pharmaceutical", "logistics", "software"],
        "keywords": ["output", "production", "volume", "capacity", "efficiency"],
        "selection_reason": "Measures the rate of completed work or production."
    },
    {
        "name": "Availability",
        "definition": "Fraction of scheduled operating time during which a system is available.",
        "unit": "%",
        "type": "Operational KPI",
        "focus": ["Operational", "Technical"],
        "industries": ["manufacturing", "pharmaceutical", "software", "energy", "logistics"],
        "keywords": ["availability", "uptime", "reliability", "downtime"],
        "selection_reason": "Measures the availability of operational resources."
    },
    {
        "name": "Downtime",
        "definition": "Duration during which a process or system is unable to operate.",
        "unit": "minutes or hours",
        "type": "Operational KPI",
        "focus": ["Operational", "Technical", "Financial"],
        "industries": ["manufacturing", "pharmaceutical", "energy", "logistics"],
        "keywords": ["downtime", "failure", "maintenance", "availability"],
        "selection_reason": "Identifies lost operating time."
    },
    {
        "name": "Resource Utilization",
        "definition": "Fraction of available resource capacity used during a defined period.",
        "unit": "%",
        "type": "Operational KPI",
        "focus": ["Operational", "Financial", "Technical"],
        "industries": ["manufacturing", "pharmaceutical", "software", "logistics", "energy"],
        "keywords": ["resource", "capacity", "utilization", "efficiency"],
        "selection_reason": "Measures how effectively available resources are used."
    },

    # ==================== QUALITY ====================

    {
        "name": "Defect Rate",
        "definition": "Percentage of produced items that fail specified quality requirements.",
        "unit": "%",
        "type": "Quality Metric",
        "focus": ["Quality", "Operational", "Financial"],
        "industries": ["manufacturing", "pharmaceutical", "food", "chemical"],
        "keywords": ["defect", "quality", "failure", "error", "waste"],
        "selection_reason": "Measures the frequency of defective outputs."
    },
    {
        "name": "Product Quality",
        "definition": "Degree to which an output satisfies defined quality specifications.",
        "unit": "Defined quality score or specification",
        "type": "Quality Metric",
        "focus": ["Quality", "Compliance"],
        "industries": ["manufacturing", "pharmaceutical", "food", "chemical"],
        "keywords": ["quality", "product", "specification", "compliance"],
        "selection_reason": "Represents conformance to product quality requirements."
    },
    {
        "name": "Consistency",
        "definition": "Degree of variation in measured output characteristics across repeated operations.",
        "unit": "Standard deviation or coefficient of variation",
        "type": "Quality Metric",
        "focus": ["Quality", "Operational"],
        "industries": ["manufacturing", "pharmaceutical", "food", "chemical"],
        "keywords": ["consistency", "variation", "repeatability", "uniformity"],
        "selection_reason": "Measures repeatability and variation in process outputs."
    },
    {
        "name": "First Pass Yield",
        "definition": "Percentage of outputs meeting quality requirements without rework.",
        "unit": "%",
        "type": "Quality KPI",
        "focus": ["Quality", "Operational", "Financial"],
        "industries": ["manufacturing", "pharmaceutical", "food"],
        "keywords": ["yield", "quality", "rework", "defect", "efficiency"],
        "selection_reason": "Measures successful production without rework."
    },

    # ==================== FINANCIAL ====================

    {
        "name": "Production Cost",
        "definition": "Total production expenditure divided by the quantity of acceptable output.",
        "unit": "currency/unit",
        "type": "Financial KPI",
        "focus": ["Financial", "Operational"],
        "industries": ["manufacturing", "pharmaceutical", "food", "chemical"],
        "keywords": ["cost", "expense", "production", "profit", "budget"],
        "selection_reason": "Measures the cost associated with producing acceptable output."
    },
    {
        "name": "Operating Cost",
        "definition": "Total expenditure required to operate a process or system during a defined period.",
        "unit": "currency/time period",
        "type": "Financial KPI",
        "focus": ["Financial", "Operational"],
        "industries": ["manufacturing", "pharmaceutical", "software", "energy", "logistics"],
        "keywords": ["cost", "operating", "expense", "budget"],
        "selection_reason": "Measures ongoing operational expenditure."
    },
    {
        "name": "Waste Rate",
        "definition": "Fraction of input material or resources that does not contribute to acceptable output.",
        "unit": "%",
        "type": "Operational KPI",
        "focus": ["Operational", "Quality", "Environmental", "Financial"],
        "industries": ["manufacturing", "pharmaceutical", "food", "chemical"],
        "keywords": ["waste", "scrap", "loss", "efficiency", "environment"],
        "selection_reason": "Measures resource loss during operations."
    },
    {
        "name": "Energy Consumption",
        "definition": "Amount of energy consumed by a process or system during a defined period.",
        "unit": "kWh",
        "type": "Environmental KPI",
        "focus": ["Environmental", "Operational", "Financial"],
        "industries": ["manufacturing", "pharmaceutical", "energy", "chemical"],
        "keywords": ["energy", "electricity", "power", "consumption", "sustainability"],
        "selection_reason": "Measures energy demand and efficiency."
    },

    # ==================== PHARMACEUTICAL MANUFACTURING ====================

    {
        "name": "Process Temperature",
        "definition": "Temperature measured at a specified location during a manufacturing operation.",
        "unit": "°C",
        "type": "Critical Process Parameter Candidate",
        "focus": ["Technical", "Quality", "Safety", "Compliance"],
        "industries": ["pharmaceutical", "chemical", "food"],
        "keywords": ["temperature", "thermal", "heating", "cooling", "reaction"],
        "selection_reason": "Candidate process variable for temperature-sensitive operations."
    },
    {
        "name": "Process Pressure",
        "definition": "Pressure measured within a specified process vessel or equipment.",
        "unit": "bar or kPa",
        "type": "Process Parameter",
        "focus": ["Technical", "Quality", "Safety"],
        "industries": ["pharmaceutical", "chemical", "manufacturing", "energy"],
        "keywords": ["pressure", "vessel", "reaction", "equipment"],
        "selection_reason": "Candidate process variable for pressure-controlled operations."
    },
    {
        "name": "Flow Rate",
        "definition": "Volume or mass of material passing through a process point per unit time.",
        "unit": "L/min or kg/hour",
        "type": "Process Parameter",
        "focus": ["Technical", "Operational", "Quality"],
        "industries": ["pharmaceutical", "chemical", "manufacturing", "energy"],
        "keywords": ["flow", "fluid", "rate", "material", "liquid"],
        "selection_reason": "Candidate variable for fluid or material transfer operations."
    },
    {
        "name": "Moisture Content",
        "definition": "Fraction of a material's mass attributable to water under a specified measurement method.",
        "unit": "% w/w",
        "type": "Process Parameter",
        "focus": ["Technical", "Quality"],
        "industries": ["pharmaceutical", "food", "chemical"],
        "keywords": ["moisture", "water", "drying", "humidity", "granulation"],
        "selection_reason": "Candidate material attribute for moisture-sensitive processing."
    },
    {
        "name": "Blend Uniformity",
        "definition": "Degree of uniformity of the distribution of a specified component within a mixture.",
        "unit": "% assay or validated variation metric",
        "type": "Quality Metric",
        "focus": ["Quality", "Compliance"],
        "industries": ["pharmaceutical", "food", "chemical"],
        "keywords": ["blend", "uniformity", "mixing", "quality", "composition"],
        "selection_reason": "Candidate quality attribute for mixing and blending operations."
    },
    {
        "name": "Batch Yield",
        "definition": "Quantity of acceptable product obtained from a batch relative to a defined theoretical or input quantity.",
        "unit": "%",
        "type": "Manufacturing KPI",
        "focus": ["Operational", "Quality", "Financial"],
        "industries": ["pharmaceutical", "manufacturing", "food", "chemical"],
        "keywords": ["batch", "yield", "production", "output", "loss"],
        "selection_reason": "Measures the output yield of a batch process."
    },
    {
        "name": "Cleaning Cycle Duration",
        "definition": "Elapsed time required to complete a defined equipment cleaning cycle.",
        "unit": "minutes or hours",
        "type": "Operational Parameter",
        "focus": ["Operational", "Compliance", "Safety"],
        "industries": ["pharmaceutical", "food", "chemical"],
        "keywords": ["cleaning", "cycle", "sanitation", "equipment", "changeover"],
        "selection_reason": "Candidate operational measure for equipment cleaning and changeover."
    },
    {
        "name": "Batch Release Lead Time",
        "definition": "Elapsed time between completion of a batch and its authorized release.",
        "unit": "hours or days",
        "type": "Operational KPI",
        "focus": ["Operational", "Quality", "Compliance"],
        "industries": ["pharmaceutical", "manufacturing"],
        "keywords": ["batch", "release", "quality control", "testing", "delivery"],
        "selection_reason": "Measures the time required to complete batch release activities."
    },
    {
        "name": "Deviation Rate",
        "definition": "Frequency of documented process deviations relative to a defined number of batches or operations.",
        "unit": "Deviations per batch or %",
        "type": "Quality KPI",
        "focus": ["Quality", "Compliance", "Safety"],
        "industries": ["pharmaceutical", "manufacturing", "chemical"],
        "keywords": ["deviation", "compliance", "failure", "process", "quality"],
        "selection_reason": "Measures recorded deviations from approved operating procedures."
    },

    # ==================== LOGISTICS ====================

    {
        "name": "Delivery Time",
        "definition": "Elapsed time between dispatch or order acceptance and delivery completion.",
        "unit": "hours or days",
        "type": "Logistics KPI",
        "focus": ["Operational", "Customer", "Financial"],
        "industries": ["logistics", "transport", "retail", "pharmaceutical"],
        "keywords": ["delivery", "shipping", "time", "transport", "lead time"],
        "selection_reason": "Measures delivery speed."
    },
    {
        "name": "On-Time Delivery Rate",
        "definition": "Percentage of deliveries completed within the agreed delivery window.",
        "unit": "%",
        "type": "Logistics KPI",
        "focus": ["Operational", "Customer"],
        "industries": ["logistics", "transport", "retail", "pharmaceutical"],
        "keywords": ["delivery", "on time", "shipping", "customer", "delay"],
        "selection_reason": "Measures delivery reliability against agreed schedules."
    },
    {
        "name": "Inventory Turnover",
        "definition": "Number of times inventory is consumed or sold and replenished during a defined period.",
        "unit": "turns per period",
        "type": "Financial KPI",
        "focus": ["Financial", "Operational"],
        "industries": ["logistics", "retail", "manufacturing", "pharmaceutical"],
        "keywords": ["inventory", "stock", "warehouse", "turnover", "supply"],
        "selection_reason": "Measures the rate of inventory movement."
    },

    # ==================== SOFTWARE / TECHNICAL ====================

    {
        "name": "Response Time",
        "definition": "Elapsed time between a request being initiated and a response being returned.",
        "unit": "ms or seconds",
        "type": "Technical KPI",
        "focus": ["Technical", "Customer"],
        "industries": ["software", "technology", "telecommunications"],
        "keywords": ["response", "latency", "request", "performance", "speed"],
        "selection_reason": "Measures system response performance."
    },
    {
        "name": "System Latency",
        "definition": "Time delay between an input, event, or request and its corresponding output or response.",
        "unit": "ms",
        "type": "Technical KPI",
        "focus": ["Technical", "Operational"],
        "industries": ["software", "technology", "telecommunications"],
        "keywords": ["latency", "delay", "response", "network", "performance"],
        "selection_reason": "Measures delay within a technical system."
    },
    {
        "name": "Error Rate",
        "definition": "Fraction of operations or requests resulting in an error under a defined measurement method.",
        "unit": "%",
        "type": "Technical KPI",
        "focus": ["Technical", "Quality"],
        "industries": ["software", "technology", "telecommunications"],
        "keywords": ["error", "failure", "accuracy", "bug", "quality"],
        "selection_reason": "Measures the frequency of technical errors."
    },
    {
        "name": "Memory Usage",
        "definition": "Amount of memory consumed by a system or process during execution.",
        "unit": "MB or GB",
        "type": "Technical KPI",
        "focus": ["Technical"],
        "industries": ["software", "technology", "telecommunications"],
        "keywords": ["memory", "resource", "performance", "system"],
        "selection_reason": "Measures memory demand."
    },
    {
        "name": "CPU Utilization",
        "definition": "Fraction of available processor capacity consumed during a defined interval.",
        "unit": "%",
        "type": "Technical KPI",
        "focus": ["Technical", "Operational"],
        "industries": ["software", "technology", "telecommunications"],
        "keywords": ["cpu", "processor", "resource", "utilization", "performance"],
        "selection_reason": "Measures processor resource usage."
    },

    # ==================== CUSTOMER / BUSINESS ====================

    {
        "name": "Customer Satisfaction",
        "definition": "Customer-reported satisfaction measured using a defined survey or feedback method.",
        "unit": "Survey score or defined index",
        "type": "Customer KPI",
        "focus": ["Customer", "Quality"],
        "industries": ["retail", "logistics", "software", "pharmaceutical", "services"],
        "keywords": ["customer", "satisfaction", "feedback", "experience", "service"],
        "selection_reason": "Measures customer-reported experience."
    },
    {
        "name": "Compliance Rate",
        "definition": "Percentage of assessed operations or records meeting defined compliance requirements.",
        "unit": "%",
        "type": "Compliance KPI",
        "focus": ["Compliance", "Safety", "Quality"],
        "industries": ["pharmaceutical", "manufacturing", "software", "energy", "services"],
        "keywords": ["compliance", "regulation", "audit", "standard", "requirements"],
        "selection_reason": "Measures conformance to defined requirements."
    },
    {
        "name": "Safety Incident Rate",
        "definition": "Frequency of recorded safety incidents relative to a defined exposure measure.",
        "unit": "Incidents per exposure unit",
        "type": "Safety KPI",
        "focus": ["Safety", "Operational", "Compliance"],
        "industries": ["manufacturing", "pharmaceutical", "energy", "chemical", "logistics"],
        "keywords": ["safety", "incident", "risk", "accident", "hazard"],
        "selection_reason": "Measures the occurrence of safety incidents."
    },
    {
        "name": "Environmental Emissions",
        "definition": "Quantity of a defined pollutant or greenhouse gas emitted during a specified operation or period.",
        "unit": "kg or tonnes of specified pollutant",
        "type": "Environmental KPI",
        "focus": ["Environmental", "Compliance"],
        "industries": ["manufacturing", "chemical", "energy", "transport"],
        "keywords": ["emissions", "pollution", "environment", "carbon", "sustainability"],
        "selection_reason": "Measures environmental emissions."
    },
]


# ------------------------------------------------------------
# INDUSTRY NORMALIZATION
# ------------------------------------------------------------

INDUSTRY_ALIASES = {
    "pharma": "pharmaceutical",
    "pharmaceuticals": "pharmaceutical",
    "drug manufacturing": "pharmaceutical",
    "drug production": "pharmaceutical",
    "medicine manufacturing": "pharmaceutical",

    "it": "software",
    "information technology": "software",
    "saas": "software",
    "software engineering": "software",
    "tech": "technology",

    "supply chain": "logistics",
    "shipping": "logistics",
    "warehouse": "logistics",
    "warehousing": "logistics",
    "transportation": "transport",

    "factory": "manufacturing",
    "industrial manufacturing": "manufacturing",

    "power": "energy",
    "renewable energy": "energy",
    "oil and gas": "energy",

    "chemical production": "chemical",
    "chemical processing": "chemical",

    "consumer goods": "retail",
    "e commerce": "retail",
    "ecommerce": "retail",
}


def normalize_industry(industry: str) -> str:
    """
    Normalize a domain label for matching against the knowledge library.
    """

    text = (industry or "").lower().strip()
    text = re.sub(r"[_-]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    if text in INDUSTRY_ALIASES:
        return INDUSTRY_ALIASES[text]

    for alias, normalized in INDUSTRY_ALIASES.items():
        if alias in text:
            return normalized

    if "pharma" in text or "drug" in text:
        return "pharmaceutical"

    if "manufactur" in text:
        return "manufacturing"

    if "software" in text or "technology" in text or "tech" in text:
        return "software"

    if "logistic" in text or "supply chain" in text:
        return "logistics"

    if "energy" in text or "power" in text:
        return "energy"

    if "chemical" in text:
        return "chemical"

    if "food" in text:
        return "food"

    if "transport" in text:
        return "transport"

    if "retail" in text:
        return "retail"

    return text


# ------------------------------------------------------------
# MATCHING AND SCORING
# ------------------------------------------------------------

def tokenize(text: str) -> set[str]:
    """
    Convert text into lowercase searchable tokens.
    """

    if not text:
        return set()

    return set(
        re.findall(r"[a-zA-Z0-9]+", text.lower())
    )


def calculate_relevance(
    parameter: dict[str, Any],
    industry: str,
    focus: list[str],
    goal: str,
    context: str,
) -> tuple[int, list[str]]:
    """
    Calculate a transparent heuristic relevance score.

    Maximum score = 10.

    Industry match: up to 4
    Focus match: up to 3
    Goal keyword match: up to 2
    Context keyword match: up to 1

    This is a heuristic ranking, not a statistically validated score.
    """

    score = 0
    reasons = []

    normalized_industry = normalize_industry(industry)

    # INDUSTRY MATCH

    if normalized_industry in parameter["industries"]:
        score += 4
        reasons.append("Industry match")

    elif normalized_industry in ("general", "unknown"):
        score += 1
        reasons.append("General-domain candidate")

    # FOCUS MATCH

    requested_focus = {
        item.lower().strip()
        for item in (focus or [])
    }

    parameter_focus = {
        item.lower().strip()
        for item in parameter["focus"]
    }

    overlap = requested_focus.intersection(parameter_focus)

    if overlap:
        focus_score = min(3, len(overlap))
        score += focus_score
        reasons.append(
            "Focus match: " + ", ".join(sorted(overlap))
        )

    # GOAL MATCH

    goal_tokens = tokenize(goal)
    keyword_tokens = tokenize(
        " ".join(parameter["keywords"])
    )

    goal_overlap = goal_tokens.intersection(keyword_tokens)

    if goal_overlap:
        score += min(2, len(goal_overlap))
        reasons.append(
            "Goal keyword match: "
            + ", ".join(sorted(goal_overlap))
        )

    # CONTEXT MATCH

    context_tokens = tokenize(context)

    context_overlap = context_tokens.intersection(keyword_tokens)

    if context_overlap:
        score += 1
        reasons.append("Additional context match")

    return min(score, 10), reasons


# ------------------------------------------------------------
# PARAMETER DISCOVERY
# ------------------------------------------------------------

def discover_parameters(
    industry: str,
    focus: list[str],
    depth: str,
    goal: str = "",
    context: str = "",
) -> list[dict[str, Any]]:
    """
    Discover and rank candidate parameters for an industry.

    Compatible with existing MCP server:

    discover_parameters(
        industry,
        focus,
        depth,
        goal,
        context
    )

    Returns a list of parameter dictionaries.
    """

    industry = (industry or "").strip()

    focus = focus or ["Technical", "Operational"]

    depth_value = (depth or "standard").lower().strip()

    depth_limits = {
        "quick": 10,
        "basic": 10,
        "standard": 20,
        "detailed": 35,
        "advanced": 35,
    }

    max_results = depth_limits.get(depth_value, 20)

    results = []

    for parameter in PARAMETER_LIBRARY:

        relevance_score, match_reasons = calculate_relevance(
            parameter=parameter,
            industry=industry,
            focus=focus,
            goal=goal,
            context=context,
        )

        # Exclude candidates with no useful industry, focus,
        # goal or context relationship.

        if relevance_score <= 0:
            continue

        item = {
            "name": parameter["name"],
            "definition": parameter["definition"],
            "unit": parameter["unit"],
            "type": parameter["type"],
            "evidence_status": "Generic candidate",
            "industry_relevance": (
                f"Candidate for {industry}; "
                "confirm with domain data and expert review"
            ),
            "relevance_score": relevance_score,
            "selection_reason": (
                "; ".join(match_reasons)
                if match_reasons
                else parameter["selection_reason"]
            ),
        }

        results.append(item)

    # Sort by relevance score, highest first.

    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True,
    )

    return results[:max_results]


# ------------------------------------------------------------
# PARAMETER VALIDATION
# ------------------------------------------------------------

def validate_parameter_definitions(
    parameters: list[dict],
) -> list[dict]:
    """
    Generate validation checks for discovered candidates.

    This is a validation checklist, not scientific verification.
    """

    validation_results = []

    for parameter in parameters:

        checks = [
            {
                "check": "Definition available",
                "status": (
                    "Present"
                    if parameter.get("definition")
                    else "Missing"
                ),
            },
            {
                "check": "Measurement unit available",
                "status": (
                    "Present"
                    if parameter.get("unit")
                    else "Missing"
                ),
            },
            {
                "check": "Domain-specific evidence",
                "status": "Requires domain validation",
            },
            {
                "check": "Operational range",
                "status": "Requires domain validation",
            },
            {
                "check": "Industry applicability",
                "status": "Requires domain validation",
            },
            {
                "check": "Measurement method",
                "status": "Requires measurement design",
            },
        ]

        validation_results.append({
            "parameter": parameter.get("name", ""),
            "definition": parameter.get("definition", ""),
            "unit": parameter.get("unit", ""),
            "checks": checks,
            "validation_status": "Requires domain validation",
        })

    return validation_results


# ------------------------------------------------------------
# DEPENDENCY ANALYSIS
# ------------------------------------------------------------

def map_dependencies() -> list[dict]:
    """
    Return general dependency hypotheses.

    These are potential relationships only.
    They are not established causal facts.
    """

    return [
        {
            "upstream": "Processing Time",
            "downstream": "Throughput",
            "relationship": "Potential inverse relationship",
            "hypothesis": (
                "Longer processing time may reduce throughput "
                "when other constraints remain unchanged."
            ),
            "evidence_status": "General hypothesis",
            "validation_method": (
                "Analyze process cycle time and output data."
            ),
        },
        {
            "upstream": "Operating Speed",
            "downstream": "Product Quality",
            "relationship": "Potential influence",
            "hypothesis": (
                "Changes in operating speed may influence "
                "output quality under some process conditions."
            ),
            "evidence_status": "General hypothesis",
            "validation_method": (
                "Evaluate speed and quality measurements "
                "using controlled experiments."
            ),
        },
        {
            "upstream": "Defect Rate",
            "downstream": "Waste Rate",
            "relationship": "Potential positive relationship",
            "hypothesis": (
                "Higher defect rates may increase material "
                "loss when defective outputs are discarded."
            ),
            "evidence_status": "General hypothesis",
            "validation_method": (
                "Compare defect counts and material loss."
            ),
        },
        {
            "upstream": "Resource Utilization",
            "downstream": "Operating Cost",
            "relationship": "Potential influence",
            "hypothesis": (
                "Resource utilization may influence operating "
                "cost depending on fixed and variable expenses."
            ),
            "evidence_status": "General hypothesis",
            "validation_method": (
                "Analyze resource usage and operating expenses."
            ),
        },
        {
            "upstream": "Energy Consumption",
            "downstream": "Operating Cost",
            "relationship": "Potential positive relationship",
            "hypothesis": (
                "Energy consumption may contribute to "
                "operating cost depending on energy prices."
            ),
            "evidence_status": "General hypothesis",
            "validation_method": (
                "Compare energy consumption and energy expenditure."
            ),
        },
    ]


# ------------------------------------------------------------
# RECOMMENDATION ENGINE
# ------------------------------------------------------------

def recommend_actions(
    goal: str,
    parameters: list[dict],
) -> list[str]:
    """
    Generate general recommendations from the goal and
    discovered candidate parameters.
    """

    goal_text = (goal or "").lower()

    recommendations = []

    recommendations.append(
        "Define the target outcome and establish a measurable baseline."
    )

    recommendations.append(
        "Confirm candidate parameter definitions, units, "
        "measurement methods and domain applicability."
    )

    if any(
        word in goal_text
        for word in ["quality", "defect", "failure", "accuracy"]
    ):
        recommendations.append(
            "Prioritize quality indicators and identify "
            "measurable defect or failure baselines."
        )

    if any(
        word in goal_text
        for word in ["cost", "profit", "financial", "expense"]
    ):
        recommendations.append(
            "Evaluate cost drivers, resource consumption "
            "and measurable financial outcomes."
        )

    if any(
        word in goal_text
        for word in ["speed", "time", "throughput", "efficiency"]
    ):
        recommendations.append(
            "Identify operational bottlenecks and measure "
            "throughput, cycle time and resource utilization."
        )

    if any(
        word in goal_text
        for word in ["safety", "risk", "hazard"]
    ):
        recommendations.append(
            "Prioritize safety-related parameters and "
            "review applicable risk controls."
        )

    if any(
        word in goal_text
        for word in ["environment", "waste", "emission", "sustainability"]
    ):
        recommendations.append(
            "Measure resource loss, energy consumption "
            "and relevant environmental indicators."
        )

    if any(
        word in goal_text
        for word in ["compliance", "regulation", "audit"]
    ):
        recommendations.append(
            "Identify applicable regulatory requirements "
            "and validate evidence of compliance."
        )

    recommendations.append(
        "Test proposed dependencies using domain data; "
        "do not assume causality."
    )

    recommendations.append(
        "Use controlled experiments or historical backtesting "
        "before implementing optimization changes."
    )

    if parameters:
        top_parameters = sorted(
            parameters,
            key=lambda item: item.get("relevance_score", 0),
            reverse=True,
        )[:5]

        names = [
            item.get("name", "")
            for item in top_parameters
            if item.get("name")
        ]

        if names:
            recommendations.append(
                "Begin domain validation with the highest-ranked "
                "candidates: " + ", ".join(names) + "."
            )

    return recommendations
