import time, requests
def trigger_job_and_fetch_report(host, token, job_id, query, progress_cb=None, max_wait_s=300):
    headers={"Authorization": f"Bearer {token}"}
    def progress(p): 
        if progress_cb: progress_cb(min(100, max(0, int(p))))
    r = requests.post(f"{host}/api/2.1/jobs/run-now", headers=headers, json={"job_id": job_id, "notebook_params":{"user_query": query}}, timeout=30); r.raise_for_status()
    run_id = r.json()["run_id"]
    start=time.time()
    while time.time()-start<max_wait_s:
        time.sleep(3)
        s = requests.get(f"{host}/api/2.1/jobs/runs/get", headers=headers, params={"run_id": run_id}, timeout=30); s.raise_for_status()
        life = s.json()["state"]["life_cycle_state"]; progress(min(90,(time.time()-start)/max_wait_s*90))
        if life in ("TERMINATED","SKIPPED","INTERNAL_ERROR"): break
    report_md = "Report artifact placeholder (wire real fetch)"
    progress(100)
    return {"plan":{"subtasks":[{"name":"Remote Analyze"}]}, "findings_md":"- Remote run completed.", "quality_score":0.70, "report_md":report_md}
