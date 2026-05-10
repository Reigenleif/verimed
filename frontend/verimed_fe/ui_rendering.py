from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .verimed-card {background: #ffffff; border: 1px solid #dbe5ef; border-radius: 18px; padding: 1rem 1.1rem; box-shadow: 0 10px 30px rgba(20, 60, 95, 0.06);}
        .verimed-kicker {color: #41607f; text-transform: uppercase; letter-spacing: .12em; font-size: .72rem;}
        .verimed-title {font-size: 1.7rem; font-weight: 750; color: #12324a; margin: 0.2rem 0 0.4rem;}
        .verimed-metric {font-size: 1rem; color: #203a52;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(title: str, helper: str, mode: str) -> None:
    st.markdown(f'<div class="verimed-card"><div class="verimed-kicker">{mode}</div><div class="verimed-title">{title}</div><div>{helper}</div></div>', unsafe_allow_html=True)


def render_health(status: dict[str, object]) -> None:
    st.sidebar.success(f"API: {status.get('status', 'unknown')} | Provider: {status.get('model_provider', 'n/a')}")


def render_trace(trace: list[dict[str, object]], advanced: bool) -> None:
    if not trace:
        st.info("No agent trace returned.")
        return
    if advanced:
        st.json(trace)
    nodes = [step["agent"] for step in trace]
    edges = "; ".join(f"{left}--> {right}" for left, right in zip(nodes, nodes[1:]))
    html = f'<div class="mermaid">graph TD; {edges};</div><script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script><script>mermaid.initialize({{startOnLoad:true}});</script>'
    components.html(html, height=260, scrolling=True)


def render_execution(result: dict[str, object], advanced: bool) -> None:
    st.subheader("Execution View")
    render_trace(result.get("agent_trace", []), advanced)


def render_result(result: dict[str, object]) -> None:
    st.metric("Verdict", result.get("verdict", "n/a"))
    st.metric("Confidence", f"{float(result.get('confidence', 0.0)):.2f}")
    st.write(result.get("explanation", ""))
    st.subheader("Claims")
    for claim in result.get("claims", []):
        st.write(f"- {claim}")
    st.subheader("Evidence")
    for item in result.get("evidence", []):
        with st.expander(item.get("title", "Evidence")):
            st.write(item.get("snippet", ""))
            st.caption(item.get("source", ""))


def render_explainability(result: dict[str, object], advanced: bool) -> None:
    st.subheader("Explainability")
    st.write(result.get("explanation", ""))
    if advanced:
        st.json(result.get("agent_trace", []))


def render_comparison(verifier: dict[str, object] | None, generator: dict[str, object] | None) -> None:
    left, right = st.columns(2)
    with left:
        st.subheader("Verified")
        if verifier:
            st.write(verifier.get("verdict", "n/a"))
            st.write(verifier.get("explanation", ""))
    with right:
        st.subheader("Generated")
        if generator:
            st.write(generator.get("generated_text", ""))
