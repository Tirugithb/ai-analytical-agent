from openai import OpenAI

client = OpenAI()

# ---------------------------
# 🔍 DETECT DATA ISSUES
# ---------------------------
def detect(df):
    issues = []

    # Example: invalid rating > 5
    if "Rating" in df.columns:
        invalid = df[df["Rating"] > 5]

        if not invalid.empty:
            issues.append({
                "type": "invalid_rating",
                "count": len(invalid)
            })

    return issues


# ---------------------------
# 🧠 BASIC EXPLAIN (fallback)
# ---------------------------
def explain(issues):
    messages = []

    for issue in issues:
        if issue["type"] == "invalid_rating":
            messages.append(
                f"{issue['count']} rows have invalid ratings (outside 0–5)."
            )

    return messages


# ---------------------------
# 🧠 AI INTENT
# ---------------------------
def decide_intent(query):
    prompt = f"""
    Classify user request into:
    - summary
    - data_quality
    - unknown

    Query: {query}

    Return only one word.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content.strip().lower()


# ---------------------------
# 🤖 AI EXPLANATION
# ---------------------------
def ai_explain(issues):
    prompt = f"""
    Explain these data issues in simple terms:

    {issues}

    Suggest how to fix them.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content

def ai_analyze(query, df):
    prompt = f"""
    You are a senior data analyst.

    Analyze the dataset and answer the user query.

    User Query:
    {query}

    Dataset:
    {df.to_dict(orient="records")}

    Return ONLY valid JSON in this format:

    {{
      "type": "summary / quality / insight",
      "table": [...],
      "insights": [
        "Business-level insight",
        "Trend or anomaly explanation"
      ],
      "issues": [
        "Data issue with reason"
      ],
      "recommendations": [
        "Actionable fix",
        "Business recommendation"
      ],
      "severity": "low / medium / high"
    }}

    Rules:
    - Do NOT add text outside JSON
    - Insights must explain WHY, not just WHAT
    - Include business impact
    - Be concise but intelligent
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content