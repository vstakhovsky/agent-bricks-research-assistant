try:
    dbutils.widgets.text("query", "What are top checkout risks in food delivery?")
except NameError:
    class _DBU:
        def __init__(self): self.store = {"query": "What are top checkout risks in food delivery?"}
        def text(self, k, v): self.store[k] = v
        def get(self, k): return self.store[k]
    dbutils = type("dbutils", (), {"widgets": _DBU()})()

query = dbutils.widgets.get("query")

import json, os, tempfile
import pandas as pd
import mlflow
plan = {"subtasks": [{"name":"Collect"},{"name":"Analyze"},{"name":"Report"}]}

findings = [
    {"risk": "Payment declines",   "confidence": 0.90, "source": "seed:checkout"},
    {"risk": "Address mismatch",   "confidence": 0.72, "source": "seed:checkout"},
    {"risk": "Fraud signals",      "confidence": 0.65, "source": "seed:checkout"},
]

quality_score = 0.80
report_md = f"""# Report
**Query:** {query}

## Findings
{"".join([f"- {f['risk']} (conf: {f['confidence']}) [{f['source']}]\n" for f in findings])}
## Quality
- score: {quality_score}
"""
experiment_path = "/Shared/agent_bricks_demo"
mlflow.set_experiment(experiment_path)

with mlflow.start_run(run_name="agent_bricks_demo") as run:
    mlflow.log_param("query", query)
    mlflow.log_metric("quality_score", quality_score)

    with tempfile.TemporaryDirectory() as td:
        # plan.json
        p = os.path.join(td, "plan.json")
        with open(p, "w") as f: json.dump(plan, f, indent=2)
        # evidence.csv
        e = os.path.join(td, "evidence.csv")
        pd.DataFrame(findings).to_csv(e, index=False)
        # report.md
        r = os.path.join(td, "report.md")
        with open(r, "w") as f: f.write(report_md)
        # upload
        mlflow.log_artifacts(td, artifact_path="agent")

# Вывод для Jobs API
print(report_md)
