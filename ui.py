import streamlit as st
import requests
import os

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Zycus AI Support Platform",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for SaaS look
st.markdown("""
<style>
    .risk-card {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        margin-bottom: 15px;
        color: #856404;
    }
    .risk-quote {
        font-style: italic;
        background-color: rgba(255, 255, 255, 0.6);
        padding: 10px;
        border-radius: 4px;
        margin-top: 10px;
        border-left: 3px solid #ffc107;
    }
    .urgency-P1 { color: #dc3545; font-weight: bold; }
    .urgency-P2 { color: #fd7e14; font-weight: bold; }
    .urgency-P3 { color: #ffc107; font-weight: bold; }
    .urgency-P4 { color: #28a745; font-weight: bold; }
    
    .section-header {
        border-bottom: 1px solid #dee2e6;
        padding-bottom: 10px;
        margin-bottom: 20px;
        margin-top: 30px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Navigation
st.sidebar.title("Zycus AI")
st.sidebar.markdown("Support Operations Platform")
page = st.sidebar.radio("Navigation", ["Ticket Triage", "TAM Account Summary"])

def render_ticket_triage():
    st.title("🎫 Ticket Triage")
    st.markdown("Automatically classify, route, and draft responses for incoming support tickets.")
    
    with st.form("triage_form"):
        subject = st.text_input("Ticket Subject", placeholder="e.g. Cannot access billing dashboard")
        body = st.text_area("Ticket Body", height=150, placeholder="Please describe the issue in detail...")
        submitted = st.form_submit_button("Run Triage", type="primary", use_container_width=True)
        
    if submitted:
        if not subject.strip() or not body.strip():
            st.warning("Please provide both a subject and ticket body.")
            return
            
        with st.spinner("Analyzing ticket..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/ticket/triage",
                    json={"subject": subject, "body": body}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    st.success("Triage Complete")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("Product", result.get("product", "N/A"))
                    col2.metric("Product Area", result.get("product_area", "N/A"))
                    col3.metric("Category", result.get("category", "N/A"))
                    
                    urgency = result.get("urgency_tier", "N/A")
                    col4.markdown(f"**Urgency Tier**<br><span class='urgency-{urgency}'>{urgency}</span>", unsafe_allow_html=True)
                    
                    st.markdown("<div class='section-header'><h5>Routing & Context</h5></div>", unsafe_allow_html=True)
                    c1, c2 = st.columns(2)
                    with c1:
                        st.info(f"**Recommended Team:** {result.get('recommended_team', 'N/A')}")
                    with c2:
                        kb_doc = result.get("matched_kb_doc")
                        if kb_doc:
                            st.info(f"**Matched KB Document:** `{kb_doc}`")
                        else:
                            st.info("**Matched KB Document:** None")
                            
                    st.markdown("<div class='section-header'><h5>Reasoning</h5></div>", unsafe_allow_html=True)
                    st.write(result.get("reasoning", "No reasoning provided."))
                    
                    st.markdown("<div class='section-header'><h5>Draft First Response</h5></div>", unsafe_allow_html=True)
                    st.text_area("Draft Response", result.get("draft_first_response", ""), height=200, disabled=True)
                    
                else:
                    st.error(f"API Error ({response.status_code}): {response.text}")
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to connect to API backend at {API_BASE_URL}. Error: {e}")

def render_tam_summary():
    st.title("📊 TAM Account Summary")
    st.markdown("Generate comprehensive account health briefings and identify escalation risks.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        account_id = st.text_input("Account ID", placeholder="e.g. ACC-3336")
    with col2:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        generate = st.button("Generate Summary", type="primary", use_container_width=True)
        
    if generate:
        if not account_id.strip():
            st.warning("Please enter an Account ID.")
            return
            
        with st.spinner(f"Aggregating data for {account_id}..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/account/summary",
                    json={"account_id": account_id.strip()}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    st.markdown(f"### Account: `{result.get('account_id')}`")
                    
                    st.markdown("<div class='section-header'><h5>Executive Summary</h5></div>", unsafe_allow_html=True)
                    st.write(result.get("executive_summary", ""))
                    
                    st.markdown("<div class='section-header'><h5>Flagged Risks</h5></div>", unsafe_allow_html=True)
                    risks = result.get("flagged_risks", [])
                    if not risks:
                        st.success("✅ No risks identified for this account.")
                    else:
                        for risk in risks:
                            risk_type = risk.get("risk_type", "Unknown").replace("_", " ").title()
                            st.markdown(f"""
                            <div class="risk-card">
                                <strong>Risk Type:</strong> {risk_type} <br/>
                                <strong>Ticket ID:</strong> {risk.get('source_ticket_id', 'N/A')} <br/>
                                <strong>Description:</strong> {risk.get('description', '')}
                                <div class="risk-quote">
                                    "{risk.get('supporting_quote', '')}"
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                    st.markdown("<div class='section-header'><h5>Talking Points</h5></div>", unsafe_allow_html=True)
                    points = result.get("talking_points", [])
                    if points:
                        for pt in points:
                            st.markdown(f"- {pt}")
                    else:
                        st.write("No specific talking points generated.")
                        
                elif response.status_code == 404:
                    st.error(f"Account '{account_id}' not found or has no recent data.")
                else:
                    st.error(f"API Error ({response.status_code}): {response.text}")
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to connect to API backend at {API_BASE_URL}. Error: {e}")

if page == "Ticket Triage":
    render_ticket_triage()
elif page == "TAM Account Summary":
    render_tam_summary()
