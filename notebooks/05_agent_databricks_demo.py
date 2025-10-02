# Databricks notebook source
# MAGIC %md
# MAGIC # Agent Bricks — Databricks Demo Notebook
# MAGIC
# MAGIC Этот ноутбук демонстрирует минимальный "агент" без внешних LLM-ключей:
# MAGIC 1) План -> 2) Сбор контекста (простейший поиск по тестовому корпусу) -> 3) Аналитика -> 4) Отчёт (Markdown)
# MAGIC + логирование плана/метрик/отчёта в MLflow (Artifacts, Params, Metrics).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 0. Controls

# COMMAND ----------

# DBTITLE 1,Widgets
dbutils.widgets.text("query", "What are top checkout risks in food delivery?", "Research query")
QUERY = dbutils.widgets.get("query")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Sample corpus (toy data)

# COMMAND ----------

import re, json, math, time
from collections import Counter
import mlflow
import pandas as pd

corpus = [
    "High checkout drop-off due to payment declines in food delivery platforms.",
    "Users complain about long address forms and confusing promo code fields.",
    "Mobile checkout often breaks on old devices and slow connections.",
    "Fraud screening sometimes blocks legitimate transactions, lowering conversion.",
    "3D Secure step adds friction. Customers abandon when they must retype card.",
    "Upsell modals slow down the path to pay and distract from confirmation.",
    "Lack of guest checkout and forced account creation leads to churn.",
    "Coupon stacking rules are unclear; customers feel cheated when discount fails.",
    "Delivery fee shown too late; sticker shock happens on final step.",
    "Apple Pay / Google Pay increase conversion when available and surfaced early."
]

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Tiny "agent" pipeline

# COMMAND ----------

def agent_plan(query: str):
    return {
        "query": query,
        "subtasks": [
            {"name": "collect"},
            {"name": "analyze"},
            {"name": "report"}
        ],
        "timestamp": time.time()
    }

def agent_collect(query: str, corpus: list, top_k: int = 5):
    # наивный keyword score
    q_tokens = [t for t in re.findall(r"[a-zA-Z0-9]+", query.lower()) if len(t) > 2]
    scored = []
    for line in corpus:
        score = sum(line.lower().count(tok) for tok in q_tokens)
        scored.append((score, line))
    scored.sort(reverse=True, key=lambda x: x[0])
    top = [x[1] for x in scored[:top_k] if x[0] > 0]
    # если ключевого совпадения нет — берём первые 3 строки «для отчёта»
    if not top:
        top = corpus[:3]
    return top

def agent_analyze(evidence: list):
    # частотки по ключевым словам как суррогат "инсайтов"
    tokens = re.findall(r"[a-zA-Z0-9]+", " ".join(evidence).lower())
    c = Counter(tokens)
    findings = []
    for k in ["payment", "declines", "address", "promo", "mobile", "fraud",
              "secure", "upsell", "guest", "account", "coupon", "discount",
              "delivery", "fee", "apple", "google", "pay"]:
        if c[k] > 0:
            findings.append(f"- {k}: {c[k]} mentions")
    quality_score = min(0.95, 0.5 + 0.05*len(set(tokens)))  # игрушечная метрика качества
    return findings, float(quality_score)

def agent_report_md(query: str, evidence: list, findings: list, quality_score: float):
    md = []
    md.append(f"**Query:** {query}\n")
    md.append("## Findings")
    md.extend(findings if findings else ["- (no strong signals in toy data)"])
    md.append("\n## Evidence (top lines)")
    for i, e in enumerate(evidence, 1):
        md.append(f"{i}. {e}")
    md.append(f"\n---\n_quality_score: **{quality_score:.2f}**_")
    return "\n".join(md)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Run

# COMMAND ----------

plan = agent_plan(QUERY)
evidence = agent_collect(QUERY, corpus, top_k=5)
findings, quality = agent_analyze(evidence)
report_md = agent_report_md(QUERY, evidence, findings, quality)

displayHTML(f"<pre>{json.dumps(plan, indent=2)}</pre>")
displayHTML(f"<pre>{report_md}</pre>")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Log to MLflow

# COMMAND ----------

import tempfile, os, json

mlflow.set_experiment("/Shared/agent_bricks_demo")

with mlflow.start_run(run_name="agent_bricks_demo") as run:
    mlflow.log_param("query", QUERY)
    mlflow.log_metric("quality_score", quality)

    # сохранить артефакты
    with open("/tmp/plan.json", "w") as f:
        json.dump(plan, f, indent=2)
    with open("/tmp/report.md", "w") as f:
        f.write(report_md)
    pd.DataFrame({"evidence": evidence}).to_csv("/tmp/evidence.csv", index=False)

    mlflow.log_artifact("/tmp/plan.json", artifact_path="agent")
    mlflow.log_artifact("/tmp/report.md", artifact_path="agent")
    mlflow.log_artifact("/tmp/evidence.csv", artifact_path="agent")

run_info = {"experiment": "/Shared/agent_bricks_demo"}
displayHTML(f"<pre>{json.dumps(run_info, indent=2)}</pre>")

# COMMAND ----------
# MAGIC %md
# MAGIC ✅ Готово. Ищите артефакты в **Experiments → /Shared/agent_bricks_demo**.
