
import streamlit as st
import fitz
import os
import re
import json
from dotenv import load_dotenv

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="ClausePilot AI",
    page_icon="📄",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY", "")

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #0e1117;
}
.block-container {
    padding-top: 2rem;
}
h1 {
    color: #ffffff;
}
.subtitle {
    color: #aab4c3;
    font-size: 16px;
}
div[data-testid="stMetric"] {
    background: #1c2430;
    padding: 15px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.title("📄 ClausePilot AI")
st.markdown(
    '<p class="subtitle">AI-Powered Contract Intelligence & Risk Analysis Platform</p>',
    unsafe_allow_html=True
)

st.divider()

# ---------------- PDF EXTRACTION ----------------

def extract_text(pdf_file):
    try:
        pdf_bytes = pdf_file.getvalue()
        document = fitz.open(stream=pdf_bytes, filetype="pdf")

        pages = []

        for page_number, page in enumerate(document):
            page_text = page.get_text()

            if page_text.strip():
                pages.append({
                    "page": page_number + 1,
                    "text": page_text
                })

        document.close()

        full_text = "\n".join(
            [page["text"] for page in pages]
        )

        return full_text, pages

    except Exception as error:
        st.error(f"PDF extraction error: {error}")
        return "", []


# ---------------- CLAUSE DETECTION ----------------

CLAUSE_PATTERNS = {
    "Payment Terms": r"payment.{0,100}",
    "Termination": r"termination.{0,150}",
    "Confidentiality": r"confidential.{0,150}",
    "Liability": r"liability.{0,150}",
    "Indemnity": r"indemnity.{0,150}",
    "Renewal": r"renewal.{0,150}",
    "Governing Law": r"governing law.{0,150}",
    "Dispute Resolution": r"dispute resolution.{0,150}",
    "Intellectual Property": r"intellectual property.{0,150}",
    "Data Protection": r"data protection.{0,150}"
}


def detect_clauses(text):
    clauses = []

    for clause_name, pattern in CLAUSE_PATTERNS.items():
        matches = re.findall(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        if matches:
            clauses.append({
                "clause": clause_name,
                "text": matches[0].strip()
            })

    return clauses


# ---------------- BASIC RISK ANALYSIS ----------------

def detect_risks(text):
    risks = []

    risk_keywords = {
        "Unlimited Liability": [
            "unlimited liability",
            "without limitation"
        ],
        "Automatic Renewal": [
            "automatically renew",
            "automatic renewal"
        ],
        "Strict Termination": [
            "immediate termination",
            "terminate without notice"
        ],
        "Penalty Clauses": [
            "penalty",
            "liquidated damages"
        ],
        "One-sided Agreement": [
            "sole discretion",
            "without prior notice"
        ],
        "Confidentiality Concerns": [
            "confidential information"
        ]
    }

    lower_text = text.lower()

    for risk_name, keywords in risk_keywords.items():
        for keyword in keywords:
            if keyword in lower_text:
                risks.append({
                    "risk": risk_name,
                    "reason": f"Potential review point found: '{keyword}'",
                    "severity": "Review Required"
                })
                break

    if not risks:
        risks.append({
            "risk": "No keyword-based risk detected",
            "reason": "Basic keyword scanning did not identify a listed risk.",
            "severity": "Manual Review Required"
        })

    return risks


# ---------------- MISSING CLAUSES ----------------

def find_missing_clauses(text):
    missing = []

    required_clauses = [
        "payment",
        "termination",
        "confidentiality",
        "liability",
        "indemnity",
        "governing law",
        "dispute resolution"
    ]

    lower_text = text.lower()

    for clause in required_clauses:
        if clause not in lower_text:
            missing.append(clause.title())

    return missing


# ---------------- AI ANALYSIS ----------------

def ai_analysis(text):
    try:
        from openai import OpenAI

        client = OpenAI(api_key=API_KEY)

        prompt = f"""
You are ClausePilot AI, a contract analysis assistant.

Analyze the following contract.

Return valid JSON with these keys:

summary: A short contract summary.

contract_type: Type of contract.

important_clauses: A list of important clauses.

potential_risks: A list of possible risks requiring human review.

missing_information: A list of missing or unclear details.

recommendations: A list of suggested review actions.

For each risk, explain why it may deserve attention.
Do not make definitive legal conclusions.
Do not invent information not present in the contract.

CONTRACT TEXT:
{text[:18000]}
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional contract intelligence assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.2
        )

        return json.loads(
            response.choices[0].message.content
        )

    except Exception as error:
        st.error(f"AI analysis failed: {error}")
        return None


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("⚙️ Settings")

    st.write("**Analysis Mode**")

    if API_KEY:
        st.success("AI Mode Available")
    else:
        st.warning("Demo Mode")
        st.caption(
            "Add an OpenAI API key to enable AI-powered analysis."
        )

    st.divider()

    st.markdown("### Platform Modules")
    st.write("📄 PDF Extraction")
    st.write("🔍 Clause Detection")
    st.write("⚠️ Risk Identification")
    st.write("🤖 AI Contract Analysis")
    st.write("📊 Report Generation")

    st.divider()

    st.caption("ClausePilot AI | Prototype V1")


# ---------------- MAIN APPLICATION ----------------

st.subheader("Upload Your Contract")

uploaded_file = st.file_uploader(
    "Upload a PDF contract",
    type=["pdf"]
)

if uploaded_file:

    st.success(f"Uploaded: {uploaded_file.name}")

    if st.button("🚀 Analyse Contract", type="primary"):

        with st.spinner("Reading and analysing contract..."):

            contract_text, pages = extract_text(uploaded_file)

            if not contract_text.strip():
                st.error(
                    "No readable text found. This may be a scanned PDF."
                )

            else:

                clauses = detect_clauses(contract_text)
                risks = detect_risks(contract_text)
                missing = find_missing_clauses(contract_text)

                ai_result = None

                if API_KEY:
                    ai_result = ai_analysis(contract_text)

                st.session_state["contract_result"] = {
                    "filename": uploaded_file.name,
                    "text": contract_text,
                    "pages": pages,
                    "clauses": clauses,
                    "risks": risks,
                    "missing": missing,
                    "ai": ai_result
                }

# ---------------- DISPLAY RESULTS ----------------

if "contract_result" in st.session_state:

    result = st.session_state["contract_result"]

    st.divider()

    st.header("📊 Contract Analysis Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Pages",
        len(result["pages"])
    )

    col2.metric(
        "Clauses Detected",
        len(result["clauses"])
    )

    col3.metric(
        "Review Points",
        len(result["risks"])
    )

    # AI SUMMARY

    ai = result["ai"]

    if ai:

        st.subheader("🤖 AI Executive Summary")

        st.write(
            ai.get(
                "summary",
                "No summary available."
            )
        )

        st.write(
            "**Contract Type:**",
            ai.get("contract_type", "Not identified")
        )

        st.divider()

        st.subheader("⚠️ AI Risk Analysis")

        for risk in ai.get("potential_risks", []):
            if isinstance(risk, dict):
                with st.expander(
                    str(risk.get("risk", "Potential Risk"))
                ):
                    st.write(risk.get("reason", ""))
            else:
                st.write("•", risk)

        st.subheader("💡 AI Recommendations")

        for recommendation in ai.get("recommendations", []):
            st.write("•", recommendation)

        st.subheader("📌 AI Missing Information")

        for item in ai.get("missing_information", []):
            st.write("•", item)

    else:

        st.subheader("📝 Basic Contract Summary")

        st.info(
            "Demo Mode: Basic keyword-based analysis is active. "
            "Add an API key for AI-generated analysis."
        )

    # DETECTED CLAUSES

    st.divider()

    st.subheader("📑 Detected Contract Clauses")

    if result["clauses"]:

        for clause in result["clauses"]:

            with st.expander(clause["clause"]):
                st.write(clause["text"])

    else:
        st.write("No matching clauses detected.")

    # BASIC RISKS

    st.divider()

    st.subheader("⚠️ Basic Risk Review")

    for risk in result["risks"]:

        st.warning(
            f'{risk["risk"]}: {risk["reason"]}'
        )

    # MISSING INFORMATION

    st.divider()

    st.subheader("🔎 Clauses Not Detected")

    if result["missing"]:

        for item in result["missing"]:
            st.write("•", item)

    else:
        st.success("All listed clause keywords were detected.")

    # FULL TEXT

    st.divider()

    with st.expander("📖 View Extracted Contract Text"):

        st.text(result["text"])

    # DOWNLOAD REPORT

    report = {
        "filename": result["filename"],
        "summary": (
            ai.get("summary", "")
            if ai else "Demo mode analysis"
        ),
        "clauses": result["clauses"],
        "basic_risks": result["risks"],
        "missing_clauses": result["missing"],
        "ai_analysis": ai
    }

    st.download_button(
        label="⬇️ Download Analysis Report (JSON)",
        data=json.dumps(report, indent=4),
        file_name="ClausePilot_Analysis_Report.json",
        mime="application/json"
    )

    st.caption(
        "Disclaimer: This tool provides preliminary contract review "
        "assistance, not legal advice. All findings require human verification."
    )

else:

    st.info(
        "Upload a PDF contract and click Analyse Contract to get started."
    )

    st.markdown("### What ClausePilot AI can do")

    col1, col2 = st.columns(2)

    with col1:
        st.write("📄 Extract contract text")
        st.write("🔍 Identify important clauses")
        st.write("⚠️ Flag potential review points")

    with col2:
        st.write("🤖 Generate AI summaries")
        st.write("📊 Create analysis reports")
        st.write("📌 Identify missing information")
