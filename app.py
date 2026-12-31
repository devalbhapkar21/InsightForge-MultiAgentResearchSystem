import streamlit as st
import os

from pipeline import run_research_pipeline

st.set_page_config(page_title="InsightForge", page_icon="⚒️", layout="wide")

# Custom CSS: controls the look of things the theme file cannot
st.markdown(
    """
    <style>
    .hero {
        background: linear-gradient(120deg, #4F46E5, #7C3AED 55%, #0D9488);
        padding: 2.2rem 2.5rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
    }
    .hero h1 { color: white; margin: 0; padding: 0; font-size: 2.6rem; }
    .hero p { color: #E0E7FF; margin: 0.5rem 0 0; font-size: 1.1rem; }

    .card {
        background: white;
        border: 1px solid #E2E8F0;
        border-top: 5px solid var(--accent);
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        min-height: 8rem;
        color: #475569;
    }
    .card b { display: block; color: var(--accent); font-size: 1.05rem; margin-bottom: 0.3rem; }

    [data-testid="stForm"] {
        background: white;
        border-radius: 14px;
        box-shadow: 0 6px 24px rgba(79, 70, 229, 0.10);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>⚒️ InsightForge</h1>
        <p>Your AI research crew: from a single topic to a reviewed report.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

AGENTS = [
    ("🔍 Search", "Finds recent, reliable sources.", "#4F46E5"),
    ("🌐 Reader", "Scrapes the most relevant page.", "#0D9488"),
    ("✍️ Writer", "Drafts a structured report.", "#7C3AED"),
    ("🧐 Critic", "Reviews the report and gives feedback.", "#D97706"),
]

# Four side-by-side cards, one per agent
for column, (name, job, color) in zip(st.columns(4), AGENTS):
    column.markdown(
        f'<div class="card" style="--accent: {color}"><b>{name}</b>{job}</div>',
        unsafe_allow_html=True,
    )
    
password = os.getenv("APP_PASSWORD")
if password and st.text_input("Password", type="password") != password:
    st.stop()

with st.form("research_form"):
    topic = st.text_input("Research topic", placeholder="e.g. Solid-state batteries")
    submitted = st.form_submit_button("Run research", type="primary")


def to_text(value):
    """Turn an agent or chain result into plain text."""
    value = getattr(value, "content", value)
    if isinstance(value, list):
        value = "\n".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in value
        )
    return str(value)


if submitted:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        st.session_state.pop("result", None)
        with st.status("Starting...", expanded=True) as status:

            def show_step(message):
                status.update(label=message)
                st.write(message)

            try:
                result = run_research_pipeline(topic.strip(), on_step=show_step)
            except Exception as error:
                status.update(label="Research failed", state="error")
                st.exception(error)
            else:
                st.session_state["result"] = result
                st.session_state["topic"] = topic.strip()
                status.update(label="Research complete", state="complete", expanded=False)

if "result" in st.session_state:
    result = st.session_state["result"]
    report = to_text(result["report"])

    st.subheader(f"Results for: {st.session_state['topic']}")

    report_tab, feedback_tab, search_tab, scraped_tab = st.tabs(
        ["📄 Report", "🧐 Critic feedback", "🔍 Search results", "🌐 Scraped content"]
    )

    with report_tab:
        st.markdown(report)
        st.download_button(
            "Download report",
            data=report,
            file_name="research_report.md",
            mime="text/markdown",
        )

    with feedback_tab:
        st.markdown(to_text(result["feedback"]))

    with search_tab:
        st.markdown(to_text(result["search_results"]))

    with scraped_tab:
        st.markdown(to_text(result["scraped_content"]))