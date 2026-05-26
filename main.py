#!/usr/bin/env python3
"""
MiMo Analyst - Natural language data analysis powered by Xiaomi MiMo AI.
Upload CSV files, ask questions in plain English, get analysis and charts.
"""

import os
import sys
import io
import traceback
from pathlib import Path

import streamlit as st
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ── Configuration ──────────────────────────────────────────────────────────────
MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")
MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://api.xiaomimo.com/v1")
MIMO_MODEL = os.getenv("MIMO_MODEL", "mimopro/mimo-v2.5")

client = OpenAI(api_key=MIMO_API_KEY, base_url=MIMO_BASE_URL)

SYSTEM_PROMPT = """You are an expert data analyst. You are given a pandas DataFrame called `df`.
The user will ask questions about the data. Respond with Python code using pandas and matplotlib
that answers the question. The code must:
1. Use the variable `df` which is already loaded.
2. Store any final answer text in a variable called `result` (string).
3. If a chart is helpful, create it using matplotlib (plt). The chart will be captured automatically.
4. Use `plt.title()`, `plt.xlabel()`, `plt.ylabel()` for clarity.
5. Use plt.tight_layout() before plt.show() if creating a chart.
6. Handle errors gracefully.
7. DO NOT import pandas or matplotlib — they are already imported.
8. DO NOT read any files — `df` is already available.

Return ONLY the Python code, no explanation, wrapped in ```python ... ```."""


def get_df_info(df: pd.DataFrame) -> str:
    """Generate a summary of the DataFrame for the LLM."""
    buf = io.StringIO()
    df.info(buf=buf)
    info_str = buf.getvalue()

    desc = df.describe(include="all").to_string()
    head = df.head(5).to_string()
    cols = ", ".join(df.columns.tolist())
    dtypes = df.dtypes.to_string()

    return f"""DataFrame Shape: {df.shape[0]} rows × {df.shape[1]} columns
Columns: {cols}

Data Types:
{dtypes}

First 5 rows:
{head}

Statistics:
{desc}

Info:
{info_str}"""


def generate_analysis(df: pd.DataFrame, question: str) -> tuple[str, str, plt.Figure | None]:
    """Ask MiMo to generate analysis code, execute it, return results."""
    df_info = get_df_info(df)

    response = client.chat.completions.create(
        model=MIMO_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Here is the DataFrame info:\n\n{df_info}\n\nQuestion: {question}",
            },
        ],
        temperature=0.2,
        max_tokens=2048,
    )

    content = response.choices[0].message.content

    # Extract code from response
    code = ""
    if "```python" in content:
        code = content.split("```python")[1].split("```")[0].strip()
    elif "```" in content:
        code = content.split("```")[1].split("```")[0].strip()
    else:
        code = content.strip()

    # Execute the generated code
    local_vars = {"df": df.copy(), "pd": pd, "plt": plt}
    fig = None
    result = ""

    try:
        plt.figure(figsize=(10, 6))
        exec(code, {"__builtins__": __builtins__}, local_vars)

        # Capture result
        result = str(local_vars.get("result", "No result variable set."))

        # Capture chart if one was created
        if plt.get_fignums():
            fig = plt.gcf()
            if not fig.get_axes():
                fig = None
        plt.close("all")

    except Exception as e:
        result = f"Error executing analysis: {e}\n\n{traceback.format_exc()}"
        plt.close("all")

    return code, result, fig


# ── Streamlit App ──────────────────────────────────────────────────────────────
def main():
    st.set_page_config(page_title="MiMo Analyst", page_icon="📊", layout="wide")
    st.title("📊 MiMo Data Analyst")
    st.caption("Natural language data analysis powered by Xiaomi MiMo AI")

    if not MIMO_API_KEY:
        st.error("⚠️ Set MIMO_API_KEY in your .env file")
        st.stop()

    # Sidebar: upload CSV
    with st.sidebar:
        st.header("📁 Data")
        uploaded = st.file_uploader("Upload CSV", type=["csv", "tsv", "xlsx"])

        if uploaded:
            try:
                if uploaded.name.endswith(".xlsx"):
                    df = pd.read_excel(uploaded)
                else:
                    sep = "\t" if uploaded.name.endswith(".tsv") else ","
                    df = pd.read_csv(uploaded, sep=sep)
                st.session_state.df = df
                st.success(f"Loaded: {df.shape[0]} rows × {df.shape[1]} cols")
            except Exception as e:
                st.error(f"Error loading file: {e}")

        if "df" in st.session_state:
            df = st.session_state.df
            st.subheader("Preview")
            st.dataframe(df.head(10), use_container_width=True)

            st.subheader("Columns")
            for col in df.columns:
                dtype = str(df[col].dtype)
                nulls = df[col].isnull().sum()
                st.caption(f"**{col}** ({dtype}) — {nulls} nulls")

    # Main area
    if "df" not in st.session_state:
        st.info("👈 Upload a CSV file to get started")
        st.markdown("""
        ### Example Questions
        - What are the top 5 values in column X?
        - Show me the distribution of ages
        - What's the correlation between X and Y?
        - Plot a bar chart of sales by region
        - Find outliers in the dataset
        - Summarize the key statistics
        """)
        return

    df = st.session_state.df

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("chart"):
                st.pyplot(msg["chart"])
            if msg.get("code"):
                with st.expander("View generated code"):
                    st.code(msg["code"], language="python")

    # Quick actions
    st.markdown("---")
    quick_qs = [
        "Show summary statistics",
        "Plot distributions of all numeric columns",
        "Find correlations between columns",
        "Show top 10 rows sorted by first numeric column",
        "Check for missing values",
    ]
    cols = st.columns(len(quick_qs))
    for i, (col, q) in enumerate(zip(cols, quick_qs)):
        if col.button(q, key=f"quick_{i}"):
            st.session_state.messages.append({"role": "user", "content": q})
            st.rerun()

    # Chat input
    if question := st.chat_input("Ask a question about your data..."):
        st.session_state.messages.append({"role": "user", "content": question})

    # Process last message if it's from user and not yet answered
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        question = st.session_state.messages[-1]["content"]

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing..."):
                code, result, fig = generate_analysis(df, question)

            st.markdown(result)
            if fig:
                st.pyplot(fig)

            with st.expander("View generated code"):
                st.code(code, language="python")

            st.session_state.messages.append({
                "role": "assistant",
                "content": result,
                "code": code,
                "chart": fig,
            })

    # Download analysis history
    if st.session_state.messages:
        with st.sidebar:
            st.markdown("---")
            history_text = "\n\n".join(
                f"{'🧑' if m['role'] == 'user' else '🤖'} {m['content']}"
                for m in st.session_state.messages
            )
            st.download_button(
                "📥 Download Chat History",
                history_text,
                "analysis_history.txt",
                mime="text/plain",
            )

            if st.button("🗑️ Clear History"):
                st.session_state.messages = []
                st.rerun()


if __name__ == "__main__":
    main()
