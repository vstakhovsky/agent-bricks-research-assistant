import os
import streamlit as st
from runner import run_local_pipeline
from client_databricks import trigger_job_and_fetch_report

st.set_page_config(page_title="Agent Bricks Research Assistant", layout="centered")
st.title("Agent Bricks Research & Analysis Assistant — Pro Full")
with st.sidebar:
    mode = st.radio("Runner Mode", ["Local Mock", "Databricks Job"])
    host = st.text_input("DATABRICKS_HOST", value=os.getenv("DATABRICKS_HOST", ""))
    token = st.text_input("DATABRICKS_TOKEN", type="password", value=os.getenv("DATABRICKS_TOKEN",""))
    job_id = st.text_input("DATABRICKS_JOB_ID", value=os.getenv("DATABRICKS_JOB_ID",""))

query = st.text_input("Research query", value="What are top checkout risks in food delivery?")
if st.button("Run"):
    if mode == "Local Mock":
        result = run_local_pipeline(query=query)
    else:
        if not (host and token and job_id):
            st.error("Set host/token/job id"); st.stop()
        progress_slot = st.empty()
        result = trigger_job_and_fetch_report(
            host=host, token=token, job_id=job_id, query=query,
            progress_cb=lambda p: progress_slot.progress(p/100.0)
        )
    st.json(result)
