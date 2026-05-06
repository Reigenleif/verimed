from __future__ import annotations

import os

import requests
import streamlit as st


API_BASE = os.getenv("VERIMED_API_BASE", "http://localhost:8000")


def analyze_uploaded_file(uploaded_file) -> dict:
    response = requests.post(
        f"{API_BASE}/api/documents/analyze",
        files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type or "application/octet-stream")},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def main() -> None:
    st.set_page_config(page_title="VeriMed", page_icon="🩺", layout="wide")
    st.title("VeriMed")
    st.caption("Medical document verification, question answering, search, and history.")
    try:
        health = requests.get(f"{API_BASE}/health", timeout=10).json()
        st.sidebar.success(f"API: {health.get('status', 'unknown')} | Provider: {health.get('model_provider', 'n/a')}")
    except requests.RequestException:
        st.sidebar.error("API is unreachable. Start FastAPI before using the UI.")

    page = st.sidebar.radio("Navigate", ["Document Testing", "Medical QA", "Claim Search", "History"])

    if page == "Document Testing":
        st.subheader("Document verification")
        uploaded_file = st.file_uploader("Upload a PDF, DOCX, or TXT document", type=["pdf", "docx", "txt"])
        if uploaded_file and st.button("Analyze document"):
            with st.spinner("Analyzing document..."):
                result = analyze_uploaded_file(uploaded_file)
            st.metric("Confidence score", f"{result['confidence_score']:.2f}")
            st.write(result["summary"])
            if result["risk_notes"]:
                st.warning("\n".join(result["risk_notes"]))
            st.json(result["claims"])
            if result["sources"]:
                st.write("Sources")
                st.write(result["sources"])

    elif page == "Medical QA":
        st.subheader("Medical question answering")
        question = st.text_area("Ask a medical question")
        if st.button("Answer question") and question.strip():
            response = requests.post(f"{API_BASE}/api/qa", json={"question": question}, timeout=60)
            response.raise_for_status()
            data = response.json()
            st.metric("Confidence", f"{data['confidence']:.2f}")
            st.write(data["answer"])
            st.write(data["sources"])

    elif page == "Claim Search":
        st.subheader("Medical claim search")
        claim = st.text_input("Enter a claim")
        if st.button("Search evidence") and claim.strip():
            response = requests.post(f"{API_BASE}/api/search", json={"claim": claim, "limit": 5}, timeout=60)
            response.raise_for_status()
            data = response.json()
            for item in data["results"]:
                with st.expander(f"{item['title']} ({item['stance']}, {item['score']:.2f})"):
                    st.write(item["snippet"])
                    st.write(item["source"])
                    if item.get("citation_url"):
                        st.write(item["citation_url"])

    else:
        st.subheader("Analysis history")
        response = requests.get(f"{API_BASE}/api/history", timeout=30)
        response.raise_for_status()
        data = response.json()
        for item in data["items"]:
            with st.expander(f"{item['document_name']} - {item['confidence_score']:.2f}"):
                st.write(item["summary"])
                st.write(item["created_at"])


if __name__ == "__main__":
    main()
