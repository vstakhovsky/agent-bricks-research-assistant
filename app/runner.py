from datetime import datetime
def run_local_pipeline(query: str):
    findings_md = "- Payment declines (conf: 0.9) [seed:checkout]"
    report_md = f"# Report\n\n**Query:** {query}\n\n## Findings\n{findings_md}\n"
    return {"plan":{"subtasks":[{"name":"Collect"}]}, "findings_md":findings_md, "quality_score":0.72, "report_md":report_md}
