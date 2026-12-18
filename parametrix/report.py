def create_report(industry,goal,r):
    lines=["# PARAMETRIX AI Report",f"**Domain:** {industry}",f"**Goal:** {goal}","","## Summary",r["summary"],"","## Candidate parameters","| Name | Definition | Unit |","|---|---|---|"]
    lines += [f"| {p['name']} | {p['definition']} | {p['unit']} |" for p in r["parameters"]]
    lines += ["","## Validation plan","| Parameter | Measurement | Validation |","|---|---|---|"]
    lines += [f"| {v['parameter']} | {v['measurement_plan']} | {v['checks']} |" for v in r["validation"]]
    lines += ["","## Dependencies","| Upstream | Relation | Downstream | Test |","|---|---|---|---|"]
    lines += [f"| {d['upstream']} | {d['relationship']} | {d['downstream']} | {d['test']} |" for d in r["dependencies"]]
    lines += ["","## Recommendations"]+["- "+x for x in r["recommendations"]]+["","## Risks"]+["- "+x for x in r["risks"]]
    return "\n".join(lines)
