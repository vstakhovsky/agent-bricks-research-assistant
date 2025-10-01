# Databricks notebook source
# MAGIC %md
# MAGIC # Agent Bricks — Databricks Demo Notebook
# MAGIC **Goal:** run an agentic research flow on Databricks, log to MLflow, and persist a Markdown report.

# COMMAND ----------

# Widgets (appear in Databricks UI)
dbutils.widgets.text("query", "What are top checkout risks in food delivery?")
dbutils.widgets.text("seed",  "checkout")  # simple deterministic seed for demo

QUERY = dbutils.widgets.get("query")
SEED  = dbutils.widgets.get("seed")

print(f"Query: {QUERY}")
print(f"Seed : {SEED}")

# COMMAND ----------

# Setup MLflow
import mlflow, time, json, textwrap, os, hashlib, random

mlflow.set_experiment("/Shared/agent-bricks-demo")  # experiment will be created if missing
run_name = f"agent_bricks_demo_{int(time.time())}"

def _hash(s: str) -> float:
    return (int(hashlib.sha256(s.encode()).hexdigest(), 16) % 100) / 100.0

# COMMAND ----------

# A very small "agentic" pipeline for demo purposes --------------------------
def plan(query: str, seed: str):
    tasks = [{"name": "Collect"}, {"name": "Analyze"}, {"name": "Report"}]
    return {"subtasks": tasks}

def collect(query: str, seed: str):
    # In a real flow you'd hit search tools, vector DB, etc.
    findings = [
        "Payment declines due to 3DS / SCA friction",
        "Address / courier mismatch leads to late deliveries",
        "Cart abandonment at promo-code step"
    ]
    # pseudo confidence from seed
    conf = round(0.7 + 0.3 * _hash(query + seed), 2)
    return findings, conf

def analyze(findings):
    bullets = "\n".join([f"- {f}" for f in findings])
    return f"## Findings\n{bullets}\n"

def make_report(query, findings_md, conf):
    body = textwrap.dedent(f"""
    **Query:** {query}

    {findings_md}
    ## Business Value
    - Reduce payment declines → +1–3% approval rate
    - Improve courier/address validation → fewer refunds
    - Streamline promo-code UX → lower cart abandonment
    """).strip()
    return "# Report\n\n" + body, conf

# COMMAND ----------

# Run & log to MLflow --------------------------------------------------------
with mlflow.start_run(run_name=run_name) as run:
    the_plan = plan(QUERY, SEED)
    findings, conf = collect(QUERY, SEED)
    findings_md = analyze(findings)
    report_md, quality = make_report(QUERY, findings_md, conf)

    # Log params/metrics/artifacts
    mlflow.log_param("query", QUERY)
    mlflow.log_param("seed", SEED)
    mlflow.log_metric("quality_score", float(quality))
    mlflow.log_text(json.dumps({"plan": the_plan}, indent=2), "plan.json")
    mlflow.log_text(findings_md, "findings.md")
    mlflow.log_text(report_md,   "report.md")

    print("MLflow run_id:", run.info.run_id)
    print("Quality score:", quality)
    print("Artifacts: plan.json, findings.md, report.md")

# COMMAND ----------
# MAGIC %md
# MAGIC ### How to view results
# MAGIC - **Experiments** → `/Shared/agent-bricks-demo` → latest run
# MAGIC - See `metrics/quality_score`, `artifacts/report.md`
