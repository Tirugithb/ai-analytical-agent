import streamlit as st
import pandas as pd
import json
import re

# 👉 AI agent
from data_agent import ai_analyze

# ---------------------------
# SAFE JSON PARSER
# ---------------------------
def safe_parse_json(response):
    try:
        return json.loads(response)
    except:
        try:
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
            return None
        except:
            return None

# ---------------------------
# AUTO FIX FUNCTION (ROBUST)
# ---------------------------
def auto_fix_data(df):
    df_fixed = df.copy()

    if "Rating" in df_fixed.columns:
        df_fixed["Rating"] = pd.to_numeric(df_fixed["Rating"], errors="coerce")
        df_fixed["Rating"] = df_fixed["Rating"].clip(lower=0, upper=5)

    return df_fixed

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(page_title="Agentic AI", layout="wide")

# ---------------------------
# SESSION STATE INIT
# ---------------------------
if "fixed_df" not in st.session_state:
    st.session_state.fixed_df = None

# ---------------------------
# HEADER
# ---------------------------
st.title("🤖 Agentic AI - Data Quality")
# ---------------------------
# INPUT
# ---------------------------
query = st.text_input("Ask something about your data")
run = st.button("Run Analysis")

# ---------------------------
# SAMPLE DATA (replace later with SQL)
# ---------------------------
df = pd.DataFrame({
    "App": ["App1", "App2", "App3"],
    "Category": ["TOOLS", "GAME", "BUSINESS"],
    "Rating": [4.5, 3.8, 6.2]  # bad data example
})

# ---------------------------
# EXECUTION
# ---------------------------
if run:

    # ❗ Validate input
    if not query.strip():
        st.warning("Please enter a query")
        st.stop()

    # 📊 DATA PREVIEW
    st.subheader("📊 Data Preview")
    st.dataframe(df, use_container_width=True)

    # 🧠 AI ANALYSIS
    st.markdown("## 🧠 AI Analysis")
    st.info("AI-generated insights based on your query")

    # 🤖 AI CALL (with spinner)
    with st.spinner("🤖 AI is analyzing your data..."):
        result = ai_analyze(query, df)

    # 🧠 PARSE RESPONSE
    parsed = safe_parse_json(result)

    # ---------------------------
    # ❌ PARSING FAILED
    # ---------------------------
    if not parsed:
        st.error("⚠️ AI response parsing failed")
        st.markdown("### 🔍 Raw AI Output")
        st.code(result)

    # ---------------------------
    # ✅ PARSING SUCCESS
    # ---------------------------
    else:

        # 📊 TABLE
        table_data = parsed.get("table")
        if isinstance(table_data, list) and table_data:
            st.subheader("📊 Result Table")
            st.dataframe(pd.DataFrame(table_data), use_container_width=True)

        # 💡 INSIGHTS
        insights = parsed.get("insights")
        if isinstance(insights, list) and insights:
            st.subheader("💡 Insights")
            for i, insight in enumerate(insights, 1):
                st.write(f"{i}. {insight}")

        # ⚠️ ISSUES
        issues = parsed.get("issues")
        if isinstance(issues, list) and issues:
            st.subheader("⚠️ Data Issues")
            for i, issue in enumerate(issues, 1):
                st.write(f"{i}. {issue}")

        # 🚀 RECOMMENDATIONS
        recs = parsed.get("recommendations")
        if isinstance(recs, list) and recs:
            st.subheader("🚀 Recommendations")
            for i, rec in enumerate(recs, 1):
                st.write(f"{i}. {rec}")

        # 🚨 SEVERITY
        severity = parsed.get("severity")
        if isinstance(severity, str):
            severity = severity.lower()
            if severity == "high":
                st.error(f"🚨 Severity: {severity.upper()}")
            elif severity == "medium":
                st.warning(f"⚠️ Severity: {severity.upper()}")
            else:
                st.success(f"✅ Severity: {severity.upper()}")

        # 🧠 TYPE (debug info)
        if parsed.get("type"):
            st.caption(f"Detected Analysis Type: {parsed['type']}")

        # ---------------------------
        # 🛠️ AUTO FIX
        # ---------------------------
        if issues:
            st.subheader("🛠️ Auto Fix Data")

            if st.button("Apply Fix"):
                st.session_state.fixed_df = auto_fix_data(df)

        # ---------------------------
        # SHOW FIXED DATA (PERSISTENT)
        # ---------------------------
        if st.session_state.fixed_df is not None:

            st.success("✅ Data cleaned successfully")

            # 🔧 Impact count
            diff = (df != st.session_state.fixed_df).sum().sum()
            st.info(f"🔧 {diff} values were corrected")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### Before")
                st.dataframe(df)

            with col2:
                st.markdown("### After")
                st.dataframe(st.session_state.fixed_df)

# ---------------------------
# FOOTER
# ---------------------------
st.divider()
st.caption("✅ UI Loaded Successfully")