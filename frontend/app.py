from __future__ import annotations

import streamlit as st

from verimed_fe.api_client import VeriMedClient
from verimed_fe.extractors import extract_text
from verimed_fe.ui_catalog import page_for, page_titles
from verimed_fe.ui_rendering import (
    inject_styles,
    render_comparison,
    render_execution,
    render_explainability,
    render_header,
    render_health,
    render_result,
)


def _payload(page, action, primary, secondary, notes, advanced):
    payload = {"content": primary, "reference": secondary or None, "image_notes": notes or None, "developer_mode": advanced}
    if page.feature == "multimodal-checker":
        payload["image_notes"] = notes or secondary or None
    return payload


def main() -> None:
    st.set_page_config(page_title="VeriMed", page_icon="🩺", layout="wide")
    inject_styles()
    client = VeriMedClient()
    try:
        render_health(client.health())
    except Exception:
        st.sidebar.error("API is unreachable. Start FastAPI before using the UI.")
    advanced = st.sidebar.toggle("Advanced mode", value=False)
    page = page_for(st.sidebar.radio("Navigate", page_titles()))
    st.title("VeriMed")
    st.caption("Feature-oriented medical trust evaluation and generation.")
    render_header(page.title, page.helper, "Advanced mode" if advanced else "Simple mode")
    action = st.selectbox("Action", page.actions)
    uploaded_file = st.file_uploader("Upload a supporting file", type=list(page.accepts_upload)) if page.accepts_upload else None
    uploaded_text = extract_text(uploaded_file.name, uploaded_file.getvalue()) if uploaded_file else ""
    primary = st.text_area(page.primary_label, value=uploaded_text, height=180)
    secondary = st.text_area(page.secondary_label, height=120) if page.secondary_label else ""
    notes = st.text_area("Image notes", height=120) if page.needs_image_notes else ""
    run = st.button("Run agentic check", use_container_width=True)
    if run:
        with st.spinner("Running agents and fetching evidence..."):
            result = client.run(page.feature, action, _payload(page, action, primary, secondary, notes, advanced))
            comparison = client.run("generate", page.generator_action, _payload(page, page.generator_action or action, primary, secondary, notes, advanced)) if page.generator_action and page.feature != "generate" else None
        tabs = st.tabs(["Execution", "Results", "Explainability", "Comparison"])
        with tabs[0]:
            render_execution(result, advanced)
        with tabs[1]:
            render_result(result)
        with tabs[2]:
            render_explainability(result, advanced)
        with tabs[3]:
            render_comparison(result if page.feature != "generate" else None, comparison)


if __name__ == "__main__":
    main()
