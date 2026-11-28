
from __future__ import annotations

import json
from uuid import uuid4
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from blog_backend import app, OUTPUT_DIR


# -----------------------------------
# 1. Helper functions
# -----------------------------------


def list_past_blogs() -> List[Path]:

    BASE_DIR = Path(__file__).resolve().parent

    # Search both locations
    search_dirs = [
        BASE_DIR,
        OUTPUT_DIR
    ]

    files = []

    for folder in search_dirs:

        if folder.exists():

            files.extend(
                p for p in folder.glob("*.md")
                if p.is_file()
            )

    # Remove duplicate paths
    files = list(set(files))

    # Newest blogs first
    files.sort(
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    return files



def read_md_file(path: Path) -> str:

    return path.read_text(
        encoding="utf-8",
        errors="replace"
    )


def extract_title(md: str, fallback: str) -> str:

    for line in md.splitlines():

        if line.startswith("# "):
            return line[2:].strip() or fallback

    return fallback


def safe_filename(title: str) -> str:

    invalid_chars = '<>:"/\\|?*'

    title = "".join(
        "-" if c in invalid_chars or ord(c) < 32 else c
        for c in title
    ).strip(" .")

    return title or "blog"


def run_graph(inputs: Dict[str, Any], config: Dict[str, Any]):

    """
    Stream LangGraph execution.
    Uses the same thread_id for the entire execution.
    """

    for update in app.stream(
        inputs,
        config=config,
        stream_mode="updates"
    ):

        yield update


# -----------------------------------
# 2. Streamlit configuration
# -----------------------------------

st.set_page_config(
    page_title="LangGraph Blog Writer",
    page_icon="✍️",
    layout="wide"
)

st.title("✍️ Blog Writing Agent")

st.caption(
    "An AI-powered technical blog generator built with LangGraph."
)


# -----------------------------------
# 3. Session state
# -----------------------------------

if "last_out" not in st.session_state:
    st.session_state["last_out"] = None

if "logs" not in st.session_state:
    st.session_state["logs"] = []

if "current_thread_id" not in st.session_state:
    st.session_state["current_thread_id"] = None


# -----------------------------------
# 4. Sidebar
# -----------------------------------

with st.sidebar:

    st.header("Generate New Blog")

    topic = st.text_area(
        "Enter your blog topic",
        height=120,
        placeholder="Example: LangGraph architecture and workflows"
    )

    run_btn = st.button(
        "🚀 Generate Blog",
        type="primary",
        use_container_width=True
    )

    st.divider()

    st.subheader("📚 Past Blogs")

    past_files = list_past_blogs()

    if not past_files:

        st.caption("No previously generated blogs found.")

    else:

        file_options = {}

        for path in past_files[:50]:

            try:
                content = read_md_file(path)
                title = extract_title(content, path.stem)

            except Exception:
                title = path.stem

            label = f"{title} ({path.name})"

            file_options[label] = path

        selected_blog = st.selectbox(
            "Select a previous blog",
            options=list(file_options.keys())
        )

        if st.button(
            "📂 Load Blog",
            use_container_width=True
        ):

            selected_path = file_options[selected_blog]

            md_text = read_md_file(selected_path)

            st.session_state["last_out"] = {
                "plan": None,
                "evidence": [],
                "sections": [],
                "final": md_text
            }

            st.session_state["current_thread_id"] = None

            st.rerun()


# -----------------------------------
# 5. Generate Blog
# -----------------------------------

if run_btn:

    if not topic.strip():

        st.warning("Please enter a blog topic.")

        st.stop()

    # Create unique thread ID

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    # Backend state inputs

    inputs = {
        "topic": topic.strip(),
        "mode": "",
        "needs_research": False,
        "queries": [],
        "evidence": [],
        "plan": None,
        "sections": [],
        "final": ""
    }

    st.session_state["current_thread_id"] = thread_id

    status = st.status(
        "Generating your blog...",
        expanded=True
    )

    progress = st.empty()

    logs = []

    try:

        # Execute LangGraph

        for update in run_graph(inputs, config):

            if not isinstance(update, dict):
                continue

            for node_name, node_output in update.items():

                status.write(
                    f"⚙️ Executing node: **{node_name}**"
                )

                logs.append(
                    f"Node completed: {node_name}"
                )

                if isinstance(node_output, dict):

                    summary = {
                        "Current node": node_name,

                        "Research evidence": len(
                            node_output.get("evidence", []) or []
                        ),

                        "Completed sections": len(
                            node_output.get("sections", []) or []
                        )
                    }

                    progress.json(summary)

        # Retrieve final graph state

        saved_state = app.get_state(config)

        out = dict(saved_state.values)

        if not out.get("final"):

            raise ValueError(
                "Graph completed but final Markdown is empty."
            )

        st.session_state["last_out"] = out

        st.session_state["logs"] = logs

        status.update(
            label="✅ Blog generated successfully!",
            state="complete",
            expanded=False
        )

        st.success("Your blog has been generated.")

    except Exception as e:

        status.update(
            label="❌ Blog generation failed",
            state="error",
            expanded=True
        )

        st.exception(e)

        logs.append(f"ERROR: {str(e)}")

        st.session_state["logs"] = logs


# -----------------------------------
# 6. Display Generated Blog
# -----------------------------------

out = st.session_state.get("last_out")

if out:

    tab_plan, tab_evidence, tab_preview, tab_logs = st.tabs(
        [
            "🧩 Plan",
            "🔎 Evidence",
            "📝 Markdown Preview",
            "🧾 Logs"
        ]
    )

    # -----------------------------------
    # Plan Tab
    # -----------------------------------

    with tab_plan:

        st.subheader("Blog Plan")

        plan = out.get("plan")

        if not plan:

            st.info("No plan available for this blog.")

        else:

            if hasattr(plan, "model_dump"):

                plan = plan.model_dump()

            st.write(
                "**Blog Title:**",
                plan.get("blog_title")
            )

            col1, col2, col3 = st.columns(3)

            col1.write(
                "**Audience:** " + str(plan.get("audience"))
            )

            col2.write(
                "**Tone:** " + str(plan.get("tone"))
            )

            col3.write(
                "**Blog Kind:** " + str(plan.get("blog_kind"))
            )

            tasks = plan.get("tasks", [])

            if tasks:

                df = pd.DataFrame(tasks)

                columns = [
                    "id",
                    "title",
                    "target_words",
                    "requires_research",
                    "requires_citations",
                    "requires_code"
                ]

                available_columns = [
                    c for c in columns if c in df.columns
                ]

                st.dataframe(
                    df[available_columns],
                    use_container_width=True,
                    hide_index=True
                )

                with st.expander("View complete task details"):

                    st.json(tasks)


    # -----------------------------------
    # Evidence Tab
    # -----------------------------------

    with tab_evidence:

        st.subheader("Research Evidence")

        evidence = out.get("evidence", []) or []

        if not evidence:

            st.info(
                "No research evidence available for this blog."
            )

        else:

            rows = []

            for item in evidence:

                if hasattr(item, "model_dump"):

                    item = item.model_dump()

                rows.append({
                    "Title": item.get("title"),
                    "Source": item.get("source"),
                    "Published": item.get("published_at"),
                    "URL": item.get("url")
                })

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True,
                column_config={
                    "URL": st.column_config.LinkColumn("URL")
                }
            )


    # -----------------------------------
    # Markdown Preview Tab
    # -----------------------------------

    with tab_preview:

        st.subheader("Generated Blog")

        final_md = out.get("final", "")

        if not final_md:

            st.warning("No Markdown content available.")

        else:

            # Display Markdown

            st.markdown(final_md)

            # Determine filename

            plan = out.get("plan")

            if hasattr(plan, "model_dump"):

                plan = plan.model_dump()

            if isinstance(plan, dict):

                title = plan.get("blog_title", "blog")

            else:

                title = extract_title(final_md, "blog")

            filename = safe_filename(title) + ".md"

            st.divider()

            st.download_button(
                label="⬇️ Download Markdown",
                data=final_md.encode("utf-8"),
                file_name=filename,
                mime="text/markdown",
                use_container_width=True
            )


    # -----------------------------------
    # Logs Tab
    # -----------------------------------

    with tab_logs:

        st.subheader("Execution Logs")

        if st.session_state["logs"]:

            st.text_area(
                "Graph execution details",
                value="\n".join(
                    st.session_state["logs"]
                ),
                height=450
            )

        else:

            st.info("No execution logs available.")

else:

    st.info(
        "Enter a topic in the sidebar and click Generate Blog to get started."
    )
