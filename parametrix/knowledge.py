
PARAMETER_PATTERNS = {
    "Universal": [
        {
            "name": "Target performance",
            "definition": "Primary measurable outcome expected from the system",
            "unit": "Domain KPI",
            "type": "Outcome",
            "evidence_status": "Requires domain verification"
        },
        {
            "name": "Baseline performance",
            "definition": "Measured outcome before intervention",
            "unit": "Same as target KPI",
            "type": "Outcome",
            "evidence_status": "Requires baseline data"
        },
        {
            "name": "Throughput",
            "definition": "Output completed per unit time",
            "unit": "Items/hour",
            "type": "Operational",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Cycle time",
            "definition": "Time required to complete one process cycle",
            "unit": "Seconds/minutes",
            "type": "Operational",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Resource utilization",
            "definition": "Share of available capacity being used",
            "unit": "%",
            "type": "Operational",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Variability",
            "definition": "Variation in a process measure over time",
            "unit": "Standard deviation / CV",
            "type": "Quality",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Failure rate",
            "definition": "Frequency of unsuccessful or faulty outcomes",
            "unit": "%",
            "type": "Quality",
            "evidence_status": "Generic candidate"
        }
    ],

    "Pharmaceutical Manufacturing": [
        {
            "name": "Granulation moisture content",
            "definition": "Moisture level of granules after wet granulation or drying",
            "unit": "% w/w",
            "type": "Critical process parameter",
            "evidence_status": "Candidate requiring product-specific verification"
        },
        {
            "name": "Granulation endpoint",
            "definition": "Process condition used to determine completion of granulation",
            "unit": "Validated endpoint measure",
            "type": "Critical process parameter",
            "evidence_status": "Candidate requiring process verification"
        },
        {
            "name": "Drying temperature",
            "definition": "Temperature used during granule drying",
            "unit": "°C",
            "type": "Process parameter",
            "evidence_status": "Candidate requiring product-specific verification"
        },
        {
            "name": "Drying time",
            "definition": "Duration of the granule drying process",
            "unit": "Minutes",
            "type": "Process parameter",
            "evidence_status": "Candidate requiring process verification"
        },
        {
            "name": "Granule particle size distribution",
            "definition": "Distribution of granule sizes after processing",
            "unit": "Micrometers",
            "type": "Material attribute",
            "evidence_status": "Candidate requiring material testing"
        },
        {
            "name": "Blend uniformity",
            "definition": "Consistency of active pharmaceutical ingredient distribution within a blend",
            "unit": "% assay / RSD",
            "type": "Quality attribute",
            "evidence_status": "Candidate requiring analytical verification"
        },
        {
            "name": "Blending time",
            "definition": "Duration of powder blending before compression",
            "unit": "Minutes",
            "type": "Process parameter",
            "evidence_status": "Candidate requiring process verification"
        },
        {
            "name": "Compression force",
            "definition": "Force applied to powder during tablet compression",
            "unit": "kN",
            "type": "Critical process parameter",
            "evidence_status": "Candidate requiring product-specific verification"
        },
        {
            "name": "Tablet hardness",
            "definition": "Mechanical resistance of a tablet to breaking",
            "unit": "N",
            "type": "Critical quality attribute",
            "evidence_status": "Candidate requiring quality testing"
        },
        {
            "name": "Tablet thickness",
            "definition": "Physical thickness of compressed tablets",
            "unit": "mm",
            "type": "Quality attribute",
            "evidence_status": "Candidate requiring quality testing"
        },
        {
            "name": "Tablet friability",
            "definition": "Tendency of tablets to lose mass through abrasion",
            "unit": "%",
            "type": "Quality attribute",
            "evidence_status": "Candidate requiring quality testing"
        },
        {
            "name": "Disintegration time",
            "definition": "Time taken for a tablet to break apart under specified test conditions",
            "unit": "Minutes",
            "type": "Quality attribute",
            "evidence_status": "Candidate requiring pharmacopeial testing"
        },
        {
            "name": "Dissolution profile",
            "definition": "Rate and extent of active ingredient release under defined test conditions",
            "unit": "% dissolved versus time",
            "type": "Critical quality attribute",
            "evidence_status": "Candidate requiring analytical verification"
        },
        {
            "name": "Coating weight gain",
            "definition": "Increase in tablet mass resulting from coating application",
            "unit": "%",
            "type": "Process parameter",
            "evidence_status": "Candidate requiring product-specific verification"
        },
        {
            "name": "Coating spray rate",
            "definition": "Rate at which coating solution is delivered during coating",
            "unit": "g/min or mL/min",
            "type": "Process parameter",
            "evidence_status": "Candidate requiring process verification"
        },
        {
            "name": "Batch yield",
            "definition": "Usable output obtained relative to expected theoretical output",
            "unit": "%",
            "type": "Operational KPI",
            "evidence_status": "Generic manufacturing measure"
        },
        {
            "name": "Batch rejection rate",
            "definition": "Fraction of manufactured batches rejected due to quality or compliance failures",
            "unit": "%",
            "type": "Quality KPI",
            "evidence_status": "Generic manufacturing measure"
        },
        {
            "name": "Manufacturing cycle time",
            "definition": "Elapsed time required to complete a manufacturing batch",
            "unit": "Hours",
            "type": "Operational KPI",
            "evidence_status": "Generic manufacturing measure"
        }
    ],

    "Technical": [
        {
            "name": "System latency",
            "definition": "Time between input and response",
            "unit": "ms",
            "type": "Technical KPI",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Availability",
            "definition": "Fraction of scheduled time the system is usable",
            "unit": "%",
            "type": "Technical KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Operational": [
        {
            "name": "Downtime",
            "definition": "Time process or asset is unavailable",
            "unit": "Hours / %",
            "type": "Operational KPI",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Schedule adherence",
            "definition": "Share of planned work completed on time",
            "unit": "%",
            "type": "Operational KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Financial": [
        {
            "name": "Unit cost",
            "definition": "Attributable cost per output unit",
            "unit": "Currency/unit",
            "type": "Financial KPI",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "Operating expenditure",
            "definition": "Recurring operating cost",
            "unit": "Currency/time",
            "type": "Financial KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Quality": [
        {
            "name": "Defect rate",
            "definition": "Outputs failing requirements",
            "unit": "%",
            "type": "Quality KPI",
            "evidence_status": "Generic candidate"
        },
        {
            "name": "First-pass yield",
            "definition": "Outputs correct without rework",
            "unit": "%",
            "type": "Quality KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Safety": [
        {
            "name": "Hazard exposure",
            "definition": "Exposure to a defined hazard",
            "unit": "Index / duration",
            "type": "Safety KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Environmental": [
        {
            "name": "Energy intensity",
            "definition": "Energy per output unit",
            "unit": "kWh/unit",
            "type": "Environmental KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Customer": [
        {
            "name": "Customer satisfaction",
            "definition": "Customer-rated experience",
            "unit": "Survey score",
            "type": "Customer KPI",
            "evidence_status": "Generic candidate"
        }
    ],

    "Compliance": [
        {
            "name": "Requirement coverage",
            "definition": "Applicable requirements with evidence",
            "unit": "%",
            "type": "Compliance KPI",
            "evidence_status": "Generic candidate"
        }
    ]
}
