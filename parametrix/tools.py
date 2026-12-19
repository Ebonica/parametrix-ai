
from typing import Any
import re


class ParameterIntegrityError(ValueError):
    """Raised when a parameter record is incomplete, duplicated, or inconsistent."""


# ============================================================
# PARAMETRIX AI - DOMAIN-AWARE PARAMETER INTELLIGENCE
# ============================================================

# These are candidate parameters, not verified scientific facts.
# No operational ranges or causal claims are fabricated.

DOMAIN_CATALOGS = {

    "pharmaceutical": [
        {
            "name": "Granulation Moisture",
            "definition": "Moisture content of granules during pharmaceutical granulation.",
            "unit": "% w/w",
            "type": "Quality",
            "categories": ["quality", "technical"],
            "reason": "Relevant to granule properties and downstream processing."
        },
        {
            "name": "Blend Uniformity",
            "definition": "Degree of consistency in the distribution of active pharmaceutical ingredient within a blend.",
            "unit": "% RSD or approved uniformity metric",
            "type": "Quality",
            "categories": ["quality", "technical"],
            "reason": "Relevant to pharmaceutical blend consistency."
        },
        {
            "name": "Dissolution Performance",
            "definition": "Rate and extent of drug release from the dosage form under a defined dissolution test.",
            "unit": "% dissolved at specified time",
            "type": "Quality",
            "categories": ["quality", "technical"],
            "reason": "Relevant to dosage-form release performance."
        },
        {
            "name": "Tablet Hardness",
            "definition": "Resistance of a compressed tablet to breaking under a defined test.",
            "unit": "N",
            "type": "Quality",
            "categories": ["quality", "technical"],
            "reason": "Relevant to tablet mechanical integrity."
        },
        {
            "name": "Tablet Compression Force",
            "definition": "Force applied during tablet compression.",
            "unit": "kN",
            "type": "Process",
            "categories": ["technical", "operational"],
            "reason": "Relevant to tablet compression and product characteristics."
        },
        {
            "name": "Coating Weight Gain",
            "definition": "Increase in tablet or pellet mass attributable to coating.",
            "unit": "%",
            "type": "Process",
            "categories": ["quality", "technical"],
            "reason": "Relevant to coating process consistency."
        },
        {
            "name": "Process Temperature",
            "definition": "Temperature measured at a specified pharmaceutical manufacturing stage.",
            "unit": "°C",
            "type": "Process",
            "categories": ["technical", "operational"],
            "reason": "Relevant to temperature-controlled process conditions."
        },
        {
            "name": "Batch Yield",
            "definition": "Usable output obtained from a batch relative to its defined input or theoretical output.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational", "financial"],
            "reason": "Relevant to manufacturing efficiency and material utilization."
        },
        {
            "name": "Batch Cycle Time",
            "definition": "Elapsed time required to complete a defined manufacturing batch process.",
            "unit": "hours",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to production throughput and scheduling."
        },
        {
            "name": "Deviation Rate",
            "definition": "Frequency of recorded manufacturing deviations relative to a defined production denominator.",
            "unit": "% or deviations per batch",
            "type": "Compliance",
            "categories": ["quality", "compliance", "operational"],
            "reason": "Relevant to process consistency and quality oversight."
        },
        {
            "name": "Cleaning Validation Status",
            "definition": "Documented status of cleaning validation against approved acceptance criteria.",
            "unit": "Pass / Fail / Pending",
            "type": "Compliance",
            "categories": ["compliance", "safety", "quality"],
            "reason": "Relevant to contamination control and manufacturing readiness."
        },
        {
            "name": "Material Rejection Rate",
            "definition": "Proportion of incoming or in-process material rejected against defined quality criteria.",
            "unit": "%",
            "type": "Quality",
            "categories": ["quality", "operational", "financial"],
            "reason": "Relevant to material quality and manufacturing waste."
        },
        {
            "name": "Equipment Utilization",
            "definition": "Fraction of available equipment time used for productive operation.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational", "financial"],
            "reason": "Relevant to production capacity and equipment efficiency."
        },
        {
            "name": "Contamination Incidence",
            "definition": "Recorded occurrence of contamination events within a defined process or facility.",
            "unit": "Events per batch or period",
            "type": "Safety",
            "categories": ["safety", "quality"],
            "reason": "Relevant to contamination risk monitoring."
        },
        {
            "name": "Environmental Monitoring Excursions",
            "definition": "Recorded environmental measurements exceeding approved monitoring limits.",
            "unit": "Events per monitoring period",
            "type": "Compliance",
            "categories": ["compliance", "safety", "quality"],
            "reason": "Relevant to facility environmental control."
        },
    ],

    "manufacturing": [
        {
            "name": "Production Throughput",
            "definition": "Quantity of finished units produced per unit of time.",
            "unit": "Units/hour",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to production capacity."
        },
        {
            "name": "Defect Rate",
            "definition": "Fraction of inspected products that fail defined quality criteria.",
            "unit": "%",
            "type": "Quality",
            "categories": ["quality"],
            "reason": "Relevant to product quality and rework."
        },
        {
            "name": "Machine Downtime",
            "definition": "Time during which production equipment is unavailable for operation.",
            "unit": "hours",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to equipment availability."
        },
        {
            "name": "Cycle Time",
            "definition": "Time required to complete one defined production cycle.",
            "unit": "seconds or minutes",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to manufacturing productivity."
        },
        {
            "name": "Material Waste Rate",
            "definition": "Proportion of input material discarded or lost during production.",
            "unit": "%",
            "type": "Environmental",
            "categories": ["environmental", "financial", "operational"],
            "reason": "Relevant to resource efficiency."
        },
        {
            "name": "Energy Consumption",
            "definition": "Energy consumed by a production process or facility.",
            "unit": "kWh",
            "type": "Environmental",
            "categories": ["environmental", "financial"],
            "reason": "Relevant to energy efficiency and operating cost."
        },
        {
            "name": "Equipment Utilization",
            "definition": "Fraction of available equipment time used productively.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational", "financial"],
            "reason": "Relevant to capacity planning."
        },
        {
            "name": "Production Cost",
            "definition": "Cost attributable to producing a defined quantity of product.",
            "unit": "Currency per unit",
            "type": "Financial",
            "categories": ["financial"],
            "reason": "Relevant to manufacturing economics."
        },
    ],

    "logistics": [
        {
            "name": "Delivery Lead Time",
            "definition": "Elapsed time between order release and delivery completion.",
            "unit": "Hours or days",
            "type": "Operational",
            "categories": ["operational", "customer"],
            "reason": "Relevant to delivery speed."
        },
        {
            "name": "On-Time Delivery Rate",
            "definition": "Fraction of deliveries completed within the agreed delivery window.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational", "customer"],
            "reason": "Relevant to delivery reliability."
        },
        {
            "name": "Inventory Turnover",
            "definition": "Number of times inventory is sold or consumed and replenished over a defined period.",
            "unit": "Turns per period",
            "type": "Operational",
            "categories": ["operational", "financial"],
            "reason": "Relevant to inventory efficiency."
        },
        {
            "name": "Order Fulfillment Rate",
            "definition": "Fraction of customer orders fulfilled according to defined requirements.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational", "customer"],
            "reason": "Relevant to service reliability."
        },
        {
            "name": "Transportation Cost",
            "definition": "Cost incurred for moving goods over a defined period or shipment volume.",
            "unit": "Currency per shipment",
            "type": "Financial",
            "categories": ["financial"],
            "reason": "Relevant to logistics cost optimization."
        },
        {
            "name": "Warehouse Utilization",
            "definition": "Fraction of usable warehouse capacity occupied by inventory.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to warehouse capacity management."
        },
        {
            "name": "Shipment Damage Rate",
            "definition": "Fraction of shipments recorded as damaged during transport or delivery.",
            "unit": "%",
            "type": "Quality",
            "categories": ["quality", "customer"],
            "reason": "Relevant to shipment quality."
        },
    ],

    "saas": [
        {
            "name": "System Availability",
            "definition": "Fraction of defined service time during which a system is available.",
            "unit": "%",
            "type": "Technical",
            "categories": ["technical", "customer"],
            "reason": "Relevant to service reliability."
        },
        {
            "name": "Response Latency",
            "definition": "Elapsed time between a request and the corresponding system response.",
            "unit": "ms",
            "type": "Technical",
            "categories": ["technical"],
            "reason": "Relevant to application responsiveness."
        },
        {
            "name": "Error Rate",
            "definition": "Fraction of requests or operations that result in defined errors.",
            "unit": "%",
            "type": "Technical",
            "categories": ["technical", "quality"],
            "reason": "Relevant to application reliability."
        },
        {
            "name": "Request Throughput",
            "definition": "Number of requests processed per unit of time.",
            "unit": "Requests/second",
            "type": "Technical",
            "categories": ["technical", "operational"],
            "reason": "Relevant to service capacity."
        },
        {
            "name": "Infrastructure Cost",
            "definition": "Cost of computing, storage, networking, and related infrastructure over a defined period.",
            "unit": "Currency per month",
            "type": "Financial",
            "categories": ["financial"],
            "reason": "Relevant to cloud cost efficiency."
        },
        {
            "name": "Customer Churn Rate",
            "definition": "Fraction of customers discontinuing a service within a defined period.",
            "unit": "%",
            "type": "Customer",
            "categories": ["customer", "financial"],
            "reason": "Relevant to customer retention."
        },
        {
            "name": "Deployment Failure Rate",
            "definition": "Fraction of software deployments that fail a defined success criterion.",
            "unit": "%",
            "type": "Technical",
            "categories": ["technical", "quality"],
            "reason": "Relevant to release reliability."
        },
    ],

    "renewable_energy": [
        {
            "name": "Energy Generation",
            "definition": "Electrical energy generated by a renewable energy installation.",
            "unit": "kWh",
            "type": "Operational",
            "categories": ["operational", "environmental"],
            "reason": "Relevant to generation performance."
        },
        {
            "name": "Conversion Efficiency",
            "definition": "Ratio of useful electrical output to defined energy input.",
            "unit": "%",
            "type": "Technical",
            "categories": ["technical", "operational"],
            "reason": "Relevant to energy conversion performance."
        },
        {
            "name": "Equipment Availability",
            "definition": "Fraction of defined time during which equipment is available for operation.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to generation reliability."
        },
        {
            "name": "Maintenance Cost",
            "definition": "Cost attributable to maintenance activities over a defined period.",
            "unit": "Currency per period",
            "type": "Financial",
            "categories": ["financial", "operational"],
            "reason": "Relevant to operating economics."
        },
        {
            "name": "Power Output Variability",
            "definition": "Variation in electrical power output over a defined time interval.",
            "unit": "kW or statistical variability metric",
            "type": "Technical",
            "categories": ["technical", "operational"],
            "reason": "Relevant to generation stability."
        },
        {
            "name": "Carbon Intensity",
            "definition": "Greenhouse gas emissions attributable to a defined unit of energy production.",
            "unit": "gCO2e/kWh",
            "type": "Environmental",
            "categories": ["environmental"],
            "reason": "Relevant to environmental performance assessment."
        },
    ],

    "food_processing": [
        {
            "name": "Processing Temperature",
            "definition": "Temperature measured at a defined food processing stage.",
            "unit": "°C",
            "type": "Process",
            "categories": ["technical", "quality", "safety"],
            "reason": "Relevant to process control and product quality."
        },
        {
            "name": "Moisture Content",
            "definition": "Amount of water present in a food product or material.",
            "unit": "%",
            "type": "Quality",
            "categories": ["quality", "technical"],
            "reason": "Relevant to product composition and consistency."
        },
        {
            "name": "Product Yield",
            "definition": "Usable product obtained relative to defined input quantity.",
            "unit": "%",
            "type": "Operational",
            "categories": ["operational", "financial"],
            "reason": "Relevant to resource efficiency."
        },
        {
            "name": "Microbial Test Result",
            "definition": "Result of a defined microbiological test for a product or process sample.",
            "unit": "Test-specific measurement",
            "type": "Safety",
            "categories": ["safety", "quality", "compliance"],
            "reason": "Relevant to microbiological quality assessment."
        },
        {
            "name": "Packaging Seal Integrity",
            "definition": "Measured or inspected integrity of a product package seal.",
            "unit": "Pass / Fail or test-specific metric",
            "type": "Quality",
            "categories": ["quality", "safety"],
            "reason": "Relevant to package integrity."
        },
        {
            "name": "Production Cycle Time",
            "definition": "Elapsed time required to complete a defined food production cycle.",
            "unit": "Minutes or hours",
            "type": "Operational",
            "categories": ["operational"],
            "reason": "Relevant to production efficiency."
        },
    ],
}


GENERIC_CATALOG = [
    {
        "name": "Product Quality",
        "definition": "Measured conformity of output against defined quality requirements.",
        "unit": "Quality-specific metric",
        "type": "Quality",
        "categories": ["quality"],
        "reason": "General quality performance candidate."
    },
    {
        "name": "Operating Cost",
        "definition": "Cost incurred while performing a defined operation.",
        "unit": "Currency per defined period or unit",
        "type": "Financial",
        "categories": ["financial"],
        "reason": "General operational cost candidate."
    },
    {
        "name": "Operational Efficiency",
        "definition": "Ratio of useful output to defined operational inputs.",
        "unit": "%",
        "type": "Operational",
        "categories": ["operational"],
        "reason": "General efficiency candidate."
    },
    {
        "name": "Process Cycle Time",
        "definition": "Elapsed time required to complete a defined process cycle.",
        "unit": "Seconds, minutes, or hours",
        "type": "Operational",
        "categories": ["operational"],
        "reason": "General process performance candidate."
    },
    {
        "name": "Error or Defect Rate",
        "definition": "Fraction of outputs that fail a defined acceptance criterion.",
        "unit": "%",
        "type": "Quality",
        "categories": ["quality", "operational"],
        "reason": "General output consistency candidate."
    },
    {
        "name": "Resource Utilization",
        "definition": "Fraction of available resources used during a defined period.",
        "unit": "%",
        "type": "Operational",
        "categories": ["operational", "financial"],
        "reason": "General resource efficiency candidate."
    },
    {
        "name": "Customer Satisfaction",
        "definition": "Measured customer perception using a defined survey or scoring method.",
        "unit": "Survey-specific score",
        "type": "Customer",
        "categories": ["customer"],
        "reason": "General customer experience candidate."
    },
    {
        "name": "Compliance Rate",
        "definition": "Fraction of assessed activities meeting defined compliance requirements.",
        "unit": "%",
        "type": "Compliance",
        "categories": ["compliance"],
        "reason": "General compliance monitoring candidate."
    },
    {
        "name": "Energy Consumption",
        "definition": "Energy used by a defined process or system.",
        "unit": "kWh",
        "type": "Environmental",
        "categories": ["environmental", "financial"],
        "reason": "General energy efficiency candidate."
    },
    {
        "name": "Waste Rate",
        "definition": "Fraction of input resources lost or discarded in a defined process.",
        "unit": "%",
        "type": "Environmental",
        "categories": ["environmental", "operational"],
        "reason": "General resource loss candidate."
    },
]


# ============================================================
# PERMANENT DATA-INTEGRITY GUARDS
# ============================================================

def _required_parameter_fields(record: dict[str, Any], location: str = "record") -> None:
    """Reject incomplete parameter records before they reach MCP/UI output."""
    if not isinstance(record, dict):
        raise ParameterIntegrityError(
            f"{location} must be a dictionary; got {type(record).__name__}."
        )

    missing = [
        field for field in ("name", "definition", "unit", "type")
        if not isinstance(record.get(field), str) or not record[field].strip()
    ]
    if missing:
        raise ParameterIntegrityError(
            f"{location} is missing valid required field(s): {', '.join(missing)}. "
            f"Record={record!r}"
        )


def audit_catalog(catalogs: dict[str, list[dict[str, Any]]]) -> None:
    """Check catalog rows and reject duplicate names with conflicting metadata."""
    for domain, items in catalogs.items():
        seen: dict[str, tuple[str, str, str]] = {}
        for index, item in enumerate(items):
            _required_parameter_fields(item, f"catalog[{domain}][{index}]")
            key = re.sub(r"\s+", " ", item["name"].lower().strip())
            signature = (item["definition"].strip(), item["unit"].strip(), item["type"].strip())
            if key in seen and seen[key] != signature:
                raise ParameterIntegrityError(
                    f"Conflicting duplicate catalog entry '{item['name']}' in domain '{domain}'."
                )
            seen[key] = signature


def audit_parameter_records(
    records: list[dict[str, Any]],
    domain: str | None = None,
) -> list[dict[str, Any]]:
    """Validate discovery output, deduplicate exact repeats, reject mismatches.

    For known domains, name/definition/unit/type must match the source catalog.
    A repeated name with different metadata is treated as corruption and raises;
    an exact duplicate is dropped so it cannot appear twice in the UI.
    """
    if not isinstance(records, list):
        raise ParameterIntegrityError(
            f"Discovery output must be a list; got {type(records).__name__}."
        )

    catalog_by_name: dict[str, dict[str, Any]] = {}
    if domain and domain in DOMAIN_CATALOGS:
        catalog_by_name = {normalize_text(item["name"]): item for item in DOMAIN_CATALOGS[domain]}

    seen: dict[str, tuple[str, str, str]] = {}
    clean: list[dict[str, Any]] = []

    for index, record in enumerate(records):
        _required_parameter_fields(record, f"discovery result[{index}]")
        name_key = normalize_text(record["name"])
        signature = (record["definition"].strip(), record["unit"].strip(), record["type"].strip())

        expected = catalog_by_name.get(name_key)
        if expected:
            expected_signature = (expected["definition"].strip(), expected["unit"].strip(), expected["type"].strip())
            if signature != expected_signature:
                raise ParameterIntegrityError(
                    f"Metadata mismatch for '{record['name']}'. Output metadata does not match "
                    f"the '{domain}' catalog. Expected definition/unit/type={expected_signature!r}; "
                    f"received={signature!r}. Record blocked from UI."
                )

        if name_key in seen:
            if seen[name_key] != signature:
                raise ParameterIntegrityError(
                    f"Conflicting duplicate parameter '{record['name']}' detected. "
                    f"First metadata={seen[name_key]!r}; later metadata={signature!r}. "
                    "Conflicting record blocked from UI."
                )
            # Exact duplicate: retain only first occurrence.
            continue

        seen[name_key] = signature
        clean.append(record)

    return clean


# Audit all built-in catalogs at module import.
audit_catalog(DOMAIN_CATALOGS)


# ============================================================
# DOMAIN DETECTION
# ============================================================

DOMAIN_ALIASES = {
    "pharmaceutical": [
        "pharma", "pharmaceutical", "pharmaceutical manufacturing",
        "drug manufacturing", "medicine manufacturing",
        "tablet manufacturing", "biopharma", "biotechnology",
        "api manufacturing", "active pharmaceutical ingredient",
        "drug production"
    ],
    "manufacturing": [
        "manufacturing", "factory", "industrial production",
        "production plant", "assembly line", "automotive manufacturing",
        "machinery production"
    ],
    "logistics": [
        "logistics", "supply chain", "transportation",
        "warehouse", "shipping", "distribution", "delivery operations"
    ],
    "saas": [
        "saas", "software", "software as a service",
        "web application", "cloud platform", "it operations",
        "software engineering", "application development"
    ],
    "renewable_energy": [
        "renewable energy", "solar", "solar power", "wind energy",
        "wind power", "energy generation", "clean energy",
        "photovoltaic", "power plant"
    ],
    "food_processing": [
        "food processing", "food manufacturing", "dairy processing",
        "beverage manufacturing", "food production",
        "packaged food", "food industry"
    ],
}


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value).lower().strip())


def detect_domain(industry: str) -> str:
    text = normalize_text(industry)

    for domain, aliases in DOMAIN_ALIASES.items():
        for alias in aliases:
            if alias in text:
                return domain

    return "generic"


def normalize_depth(depth: str) -> str:
    value = normalize_text(depth)

    if value in ["quick", "basic", "simple"]:
        return "basic"

    if value in ["detailed", "advanced", "deep"]:
        return "advanced"

    return "standard"


def depth_limit(depth: str) -> int:
    normalized = normalize_depth(depth)

    if normalized == "basic":
        return 8

    if normalized == "advanced":
        return 35

    return 20


# ============================================================
# PARAMETER DISCOVERY
# ============================================================

def discover_parameters(
    industry: str,
    focus: list[str],
    depth: str,
    goal: str = "",
    context: str = "",
) -> list[dict[str, Any]]:

    domain = detect_domain(industry)

    catalog = DOMAIN_CATALOGS.get(domain, GENERIC_CATALOG)

    focus_text = normalize_text(" ".join(focus or []))
    goal_text = normalize_text(goal)
    context_text = normalize_text(context)

    combined_text = f"{focus_text} {goal_text} {context_text}"

    focus_categories = {
        "technical": ["technical", "technology", "system", "performance"],
        "operational": ["operational", "operations", "process", "efficiency"],
        "financial": ["financial", "finance", "cost", "profit", "budget"],
        "quality": ["quality", "defect", "accuracy", "consistency"],
        "safety": ["safety", "risk", "hazard", "security"],
        "environmental": ["environmental", "energy", "sustainability", "waste"],
        "customer": ["customer", "satisfaction", "experience", "service"],
        "compliance": ["compliance", "regulation", "audit", "governance"],
    }

    active_categories = set()

    for category, keywords in focus_categories.items():
        if any(keyword in combined_text for keyword in keywords):
            active_categories.add(category)

    results = []

    for item in catalog:

        name = item["name"]
        definition = item["definition"]
        categories = item.get("categories", [])

        score = 0.65
        reasons = []

        # Domain-specific catalog gives an initial relevance advantage.
        if domain != "generic":
            score += 0.15
            reasons.append("Matched industry-specific candidate catalog")

        # Match the user goal to the parameter's name and definition.
        parameter_text = normalize_text(name + " " + definition)

        goal_words = set(re.findall(r"[a-z]{3,}", goal_text))
        parameter_words = set(re.findall(r"[a-z]{3,}", parameter_text))

        overlap = goal_words.intersection(parameter_words)

        if overlap:
            score += min(0.15, 0.04 * len(overlap))
            reasons.append("Textual relevance to stated goal")

        # Match the user's requested focus.
        if active_categories and any(
            category in active_categories for category in categories
        ):
            score += 0.10
            reasons.append("Matches requested focus category")

        # Direct name or definition match.
        if focus_text and any(
            token in parameter_text
            for token in re.findall(r"[a-z]{3,}", focus_text)
        ):
            score += 0.10
            reasons.append("Matches user focus keywords")

        score = min(round(score, 2), 0.99)

        result = {
            "name": name,
            "definition": definition,
            "unit": item["unit"],
            "type": item["type"],
            "evidence_status": (
                "Domain-specific candidate; validation required"
                if domain != "generic"
                else "Generic candidate; validation required"
            ),
            "industry_relevance": (
                "Industry-specific candidate"
                if domain != "generic"
                else "General candidate"
            ),
            "relevance_score": score,
            "selection_reason": (
                "; ".join(reasons)
                if reasons
                else item["reason"]
            ),
        }

        results.append(result)

    # Sort candidates by relevance, highest first.
    results.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    selected = results[:depth_limit(depth)]
    # Integrity gate: do not send malformed or mismatched metadata downstream.
    return audit_parameter_records(selected, domain=domain)


# ============================================================
# PARAMETER VALIDATION
# ============================================================

def validate_parameter_definitions(
    parameters: list[dict]
) -> list[dict]:

    # Validate input first; MCP callers may pass malformed records.
    parameters = audit_parameter_records(parameters)
    validation_results = []

    for parameter in parameters:

        name = parameter.get("name", "Unknown")
        definition = parameter.get("definition", "")
        unit = parameter.get("unit", "")

        checks = {
            "definition_available": bool(definition),
            "measurement_unit_available": bool(unit),
            "source_identified": False,
            "operational_range_verified": False,
            "industry_applicability_verified": False,
            "measurement_method_defined": False,
            "data_quality_checked": False,
        }

        validation_results.append({
            "parameter": name,
            "definition": definition,
            "unit": unit,
            "checks": checks,
            "validation_status": "Requires domain validation",
            "validation_note": (
                "Candidate generated by PARAMETRIX AI. "
                "Verify against authoritative industry sources, "
                "measurement methods, actual data, and applicable "
                "operational requirements before use."
            ),
        })

    return validation_results


# ============================================================
# DEPENDENCY ANALYSIS
# ============================================================

def map_dependencies() -> list[dict]:

    return [
        {
            "upstream": "Process Temperature",
            "downstream": "Product Quality",
            "relationship": "Potential influence",
            "evidence_status": "Hypothesis; domain validation required",
            "explanation": (
                "Temperature may influence quality depending on "
                "the process, materials, and operating conditions."
            ),
        },
        {
            "upstream": "Processing Time",
            "downstream": "Production Throughput",
            "relationship": "Potential influence",
            "evidence_status": "Hypothesis; domain validation required",
            "explanation": (
                "Processing duration may influence throughput "
                "under defined production conditions."
            ),
        },
        {
            "upstream": "Equipment Utilization",
            "downstream": "Operating Cost",
            "relationship": "Potential influence",
            "evidence_status": "Hypothesis; domain validation required",
            "explanation": (
                "Equipment utilization may affect cost depending "
                "on capacity, energy, labor, and maintenance."
            ),
        },
        {
            "upstream": "Defect Rate",
            "downstream": "Material Waste Rate",
            "relationship": "Potential influence",
            "evidence_status": "Hypothesis; domain validation required",
            "explanation": (
                "Defects may contribute to material loss, "
                "scrap, or rework."
            ),
        },
        {
            "upstream": "System Latency",
            "downstream": "System Performance",
            "relationship": "Potential influence",
            "evidence_status": "Hypothesis; domain validation required",
            "explanation": (
                "Latency may affect user-perceived performance "
                "depending on the application and workload."
            ),
        },
        {
            "upstream": "Energy Consumption",
            "downstream": "Operating Cost",
            "relationship": "Potential influence",
            "evidence_status": "Hypothesis; domain validation required",
            "explanation": (
                "Energy consumption may contribute to operating "
                "cost depending on the energy pricing model."
            ),
        },
    ]


# ============================================================
# GOAL-BASED RECOMMENDATIONS
# ============================================================

def recommend_actions(
    goal: str,
    parameters: list[dict]
) -> list[str]:

    goal_text = normalize_text(goal)

    recommendations = []

    if any(word in goal_text for word in [
        "quality", "defect", "accuracy", "consistency"
    ]):
        recommendations.append(
            "Prioritize quality-related parameters and define "
            "measurable acceptance criteria."
        )

    if any(word in goal_text for word in [
        "cost", "expense", "budget", "profit"
    ]):
        recommendations.append(
            "Identify cost drivers and compare cost per defined "
            "unit of output."
        )

    if any(word in goal_text for word in [
        "efficiency", "productivity", "throughput", "speed"
    ]):
        recommendations.append(
            "Measure throughput, cycle time, and resource "
            "utilization using consistent time intervals."
        )

    if any(word in goal_text for word in [
        "safety", "risk", "hazard", "contamination"
    ]):
        recommendations.append(
            "Prioritize safety-related measurements, approved "
            "risk criteria, and documented control procedures."
        )

    if any(word in goal_text for word in [
        "compliance", "regulation", "audit", "validation"
    ]):
        recommendations.append(
            "Verify candidate parameters against applicable "
            "regulatory requirements and approved documentation."
        )

    if any(word in goal_text for word in [
        "sustainability", "environment", "energy", "waste"
    ]):
        recommendations.append(
            "Track energy consumption, material waste, and "
            "environmental indicators using defined denominators."
        )

    recommendations.extend([
        "Validate parameter definitions, measurement units, "
        "and data collection methods before operational use.",
        "Identify authoritative sources and confirm domain "
        "applicability for every selected parameter.",
        "Do not treat proposed parameter dependencies as proven "
        "causal relationships without supporting evidence.",
        "Establish baseline values from actual domain data before "
        "setting targets or recommending process changes.",
    ])

    if not parameters:
        recommendations.insert(
            0,
            "No parameter candidates were returned. Review the "
            "industry description, goal, and focus inputs."
        )

    return recommendations