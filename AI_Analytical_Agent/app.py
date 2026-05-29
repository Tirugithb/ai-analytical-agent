import streamlit as st
import pyodbc
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(
    page_title="AI App Analytics",
    page_icon="🤖",
    layout="wide"
)

# # ---------------------------
# # 🎨 UI STYLES
# # ---------------------------
st.markdown("""
<style>

/* ✅ Sticky header (not fully fixed, but behaves like fixed) */
.title {
    position: sticky;
    top: 0;

    background: white;
    z-index: 999;

    font-size: 30px;
    font-weight: 700;

    padding: 10px 0;
    margin-bottom: 5px;
}

/* Subtitle */
.subtitle {
    color: #6c757d;
    font-size: 14px;
    margin-bottom: 10px;
}

/* Chat input */
div[data-testid="stChatInput"] {
    max-width: 750px;
    margin: auto;
}

</style>
""", unsafe_allow_html=True)

# ✅ Streamlit content (correct approach)
# st.markdown('<div class="title">🤖 AI Analytics</div>', unsafe_allow_html=True)
# st.markdown('<div class="subtitle">Ask questions...</div>', unsafe_allow_html=True)
# st.divider()


# ---------------------------
# 🎨 UI STYLES
# ---------------------------
st.markdown("""
<style>

/* Push content below header */
.block-container {
    padding-top: 25px;
}

/* ✅ FIXED HEADER ABOVE SIDEBAR */
.header-fixed {
    position: fixed;
    top: 50px;

    left: 0;
    right: 0;

    background: white;

    z-index: 99999;   /* 🔥 VERY HIGH (key fix) */

    padding: 12px 20px;

    font-size: 26px;
    font-weight: 700;
}

/* Optional: give space from sidebar */
.header-fixed span {
    margin-left: 340px;   /* adjust if needed */
}

/* Chat input */
div[data-testid="stChatInput"] {
    max-width: 750px;
    margin: auto;
}

[data-testid="stDataFrame"] div {
    font-size: 12px !important;
}

[data-testid="stDataFrame"] th:first-child,
[data-testid="stDataFrame"] td:first-child {
    width: 50px !important;
    max-width: 50px !important;
    text-align: left !important;
}

</style>

<div class="header-fixed">
    <span>🤖 AI Analytics</span>
</div>
""", unsafe_allow_html=True)

# ---------------------------
# SESSION STATE
# ---------------------------
if "history" not in st.session_state:
    st.session_state.history = []

if "example" not in st.session_state:
    st.session_state.example = ""

# ---------------------------
# 💡 RIGHT SIDEBAR (SUGGESTIONS)
# ---------------------------
with st.sidebar:

    st.markdown("### 💡 Suggestions")

    # if not st.session_state.history:
    if True:

        if st.button("🔥 Top Apps"):
            st.session_state.example = "Show top apps"
            st.rerun()

        if st.button("📊 Category Summary"):
            st.session_state.example = "Summarize categories"
            st.rerun()

        if st.button("🆕 Latest Apps"):
            st.session_state.example = "Show latest apps"
            st.rerun()

        st.caption("💡 Click a suggestion to auto-run")

# ---------------------------
# DB CONNECTION
# ---------------------------
conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=AP-487C8G3;"
    "DATABASE=TiruAutomation;"
    "UID=etl_user;"
    "PWD=etl123;"
    "TrustServerCertificate=yes;"
)

# ---------------------------
# 💬 CHAT UI
# ---------------------------
for item in st.session_state.history:

    # 👤 USER MESSAGE
    with st.chat_message("user"):
        st.markdown(f"💬 {item['request']}")

    # 🤖 ASSISTANT MESSAGE
    with st.chat_message("assistant"):
        st.markdown(f"🧠 **Intent:** `{item['intent'].upper()}`")

        # ---------------------------
        # 📊 TABLE
        # ---------------------------

        # Handle summary separately
        if item["intent"] == "summary":
            df_display = (
                item["data"]
                .sort_values(by="TotalApps", ascending=False)
                .head(8)
                .reset_index(drop=True)
            )
        else:
            df_display = item["data"].copy().head(8).reset_index(drop=True)

        # Add S.No
        df_display.insert(0, "S.No", range(1, len(df_display) + 1))

        # ✅ Fix Rating decimals
        if "Rating" in df_display.columns:
            df_display["Rating"] = df_display["Rating"].round(2)

        # Convert to string for left alignment
        for col in ["S.No", "Rating", "TotalApps"]:
            if col in df_display.columns:
                df_display[col] = df_display[col].astype(str)

        # ✅ Use wider center (IMPORTANT FIX)
        col1, col2, col3 = st.columns([1, 10, 1])

        with col2:
            st.dataframe(
                df_display,
                height=220,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No": st.column_config.TextColumn(width=50),
                    "App": st.column_config.TextColumn(width=350),  # 👈 reduced slightly
                    "Category": st.column_config.TextColumn(width=120),
                    "Rating": st.column_config.TextColumn(width=100),
                    "Last Updated": st.column_config.TextColumn(width=140),  # 👈 if exists
                    "TotalApps": st.column_config.TextColumn(width=120),
                }
            )

        # ---------------------------
        # 📊 GRAPH (SUMMARY)
        # ---------------------------
        if item["intent"] == "summary":

            df = (
                item["data"]
                .sort_values(by="TotalApps", ascending=False)
                .head(7)
            )

            fig, ax = plt.subplots(figsize=(5.5, 2.4))  # compact size

            ax.barh(df["Category"], df["TotalApps"])

            # ✅ Smart value labels (inside for big bars, outside for small)
            max_val = max(df["TotalApps"])

            for i, v in enumerate(df["TotalApps"]):
                if v > max_val * 0.85:
                    ax.text(v - max_val * 0.08, i, str(v),
                            va='center', fontsize=7, color='white')
                else:
                    ax.text(v + max_val * 0.01, i, str(v),
                            va='center', fontsize=7)

            # Fonts
            ax.tick_params(axis='x', labelsize=7)
            ax.tick_params(axis='y', labelsize=7)

            ax.set_title("Apps by Category", fontsize=9)

            # ✅ Show full box (or use modern style below)
            for spine in ax.spines.values():
                spine.set_visible(True)

            # Optional modern clean UI (uncomment if needed)
            # ax.spines[['top', 'right']].set_visible(False)

            # Better spacing
            plt.subplots_adjust(
                left=0.32,
                right=0.95,
                top=0.85,
                bottom=0.22
            )

            # ✅ Center graph (aligned with table)
            col1, col2, col3 = st.columns([2, 6, 2])
            with col2:
                st.pyplot(fig)

        # ---------------------------
        # ℹ️ INFO BLOCKS
        # ---------------------------
        elif item["intent"] == "top":
            st.info("Top rated apps based on rating")

        elif item["intent"] == "latest":
            st.info("Most recently updated apps")


# ---------------------------
# 🧹 FLOATING CLEAR BUTTON
# ---------------------------
if st.session_state.history:
    st.markdown('<div class="clear-btn">', unsafe_allow_html=True)

    if st.button("🧹 Clear", key="clear_btn"):
        st.session_state.history = []
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------
# 💬 CHAT INPUT
# ---------------------------
request = st.chat_input("Ask your question...")

# ✅ Handle sidebar auto-trigger
if not request and st.session_state.example:
    request = st.session_state.example
    st.session_state.example = ""

# ---------------------------
# 🤖 PROCESS LOGIC
# ---------------------------
if request:

    req = request.lower()

    if any(w in req for w in ["latest", "recent", "new"]):
        intent = "latest"
    elif any(w in req for w in ["top", "best", "highest"]):
        intent = "top"
    elif any(w in req for w in ["summary", "summarize", "count"]):
        intent = "summary"
    else:
        intent = "default"

    if intent == "latest":
        query = """
        SELECT TOP 5 App, Category, Rating, Last_Updated
        FROM DataOps.GooglePlayStore
        ORDER BY Last_Updated DESC
        """
    elif intent == "top":
        query = """
        SELECT TOP 5 App, Category, Rating
        FROM DataOps.GooglePlayStore
        ORDER BY Rating DESC
        """
    elif intent == "summary":
        query = """
        SELECT Category, COUNT(*) TotalApps
        FROM DataOps.GooglePlayStore
        GROUP BY Category
        ORDER BY TotalApps DESC
        """
    else:
        query = "SELECT TOP 5 * FROM DataOps.GooglePlayStore"

    df = pd.read_sql(query, conn)

    st.session_state.history.append({
        "request": request,
        "intent": intent,
        "data": df
    })

    st.rerun()

# ---------------------------
# CLOSE CONNECTION
# ---------------------------
conn.close()