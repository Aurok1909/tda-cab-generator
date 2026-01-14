"""
Streamlit Frontend for TDA & CAB Document Generator
Chrome-style tabs with multi-step form and document generation
"""

import streamlit as st
import requests
from datetime import date
import json
from io import BytesIO

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="TDA & CAB Document Generator",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Chrome-style tabs
st.markdown("""
<style>
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    .main-header {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
        padding: 1rem 0;
        margin-bottom: 0.5rem;
    }
    
    /* Main container for tabs and content */
    .tabs-wrapper {
        background: white;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        overflow: hidden;
    }
    
    /* Chrome-style tabs container */
    .tabs-container {
        background: #dee1e6;
        padding: 4px 4px 0 4px;
        display: flex;
        gap: 2px;
        overflow-x: auto;
        white-space: nowrap;
    }
    
    /* Individual tab styling */
    .tab {
        padding: 6px 12px;
        background: #9ca3af;
        color: #4b5563;
        border-radius: 6px 6px 0 0;
        cursor: pointer;
        font-size: 0.75rem;
        font-weight: 500;
        transition: all 0.2s ease;
        min-width: 90px;
        text-align: center;
        flex-shrink: 0;
    }
    
    .tab:hover {
        background: #b8bdc4;
    }
    
    .tab.active {
        background: white;
        color: #1f77b4;
        font-weight: 600;
    }
    
    .tab.completed {
        background: #d1fae5;
        color: #065f46;
    }
    
    .tab.completed:hover {
        background: #a7f3d0;
    }
    
    .tab.active.completed {
        background: white;
        color: #059669;
    }
    
    /* Content area - directly attached to tabs */
    .content-area {
        background: white;
        padding: 1.5rem;
        margin: 0;
    }
    
    .step-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin: 0 0 1rem 0;
        border-bottom: 2px solid #e5e7eb;
        padding-bottom: 0.5rem;
    }
    
    .success-box {
        padding: 1rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.25rem;
        color: #155724;
    }
    
    .error-box {
        padding: 1rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.25rem;
        color: #721c24;
    }
    
    /* Button styling */
    .stButton>button[kind="primary"] {
        color: white !important;
        background-color: #1f77b4;
    }
    
    /* Remove extra spacing */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    
    /* Remove gap between elements */
    .element-container {
        margin-bottom: 0 !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "current_tab" not in st.session_state:
    st.session_state.current_tab = 0
if "form_data" not in st.session_state:
    st.session_state.form_data = {}
if "uploaded_diagram" not in st.session_state:
    st.session_state.uploaded_diagram = None
if "completed_tabs" not in st.session_state:
    st.session_state.completed_tabs = set()

# Tab definitions
TABS = [
    "Project Info",
    "Team & Sign-off",
    "Scope & Requirements",
    "Design & Impact",
    "Infrastructure",
    "Security & Risks",
    "Accounts & Firewall",
    "Security Logging",
    "Assurance & Limitations",
    "CAB & Implementation",
    "Costs & Risks",
    "Design Diagram",
    "Review & Generate"
]

# Helper functions
def save_form_data(data):
    st.session_state.form_data.update(data)

def mark_tab_completed(tab_index):
    st.session_state.completed_tabs.add(tab_index)

def switch_tab(tab_index):
    st.session_state.current_tab = tab_index
    st.rerun()

def next_tab():
    mark_tab_completed(st.session_state.current_tab)
    if st.session_state.current_tab < len(TABS) - 1:
        st.session_state.current_tab += 1
        st.rerun()

def prev_tab():
    if st.session_state.current_tab > 0:
        st.session_state.current_tab -= 1
        st.rerun()

@st.cache_data(ttl=60)
def check_api_health():
    """Check API health with caching (60 second TTL)"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        if response.status_code == 200:
            return "connected"
        else:
            return "error"
    except:
        return "offline"

def upload_diagram(file):
    """Upload diagram to backend"""
    try:
        files = {"file": (file.name, file.getvalue(), file.type)}
        data = {"diagram_id": "design_diagram"}
        response = requests.post(f"{API_BASE_URL}/api/v1/upload-diagram", files=files, data=data)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, response.text
    except Exception as e:
        return False, str(e)

def generate_document(json_data):
    """Generate document from backend"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/v1/generate",
            json=json_data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            return True, response.content
        else:
            return False, response.text
    except Exception as e:
        return False, str(e)

# Header
st.markdown('<div class="main-header">TDA & CAB Document Generator</div>', unsafe_allow_html=True)

# Handle URL parameter for tab switching
query_params = st.query_params
if "tab" in query_params:
    try:
        tab_index = int(query_params["tab"])
        if 0 <= tab_index < len(TABS):
            st.session_state.current_tab = tab_index
    except:
        pass

# Start wrapper for tabs and content
st.markdown('<div class="tabs-wrapper">', unsafe_allow_html=True)

# Chrome-style tabs
tabs_html = '<div class="tabs-container">'
for i, tab_name in enumerate(TABS):
    active_class = "active" if i == st.session_state.current_tab else ""
    completed_class = "completed" if i in st.session_state.completed_tabs else ""
    tabs_html += f'<div class="tab {active_class} {completed_class}" onclick="window.location.href=\'?tab={i}\'">{tab_name}</div>'
tabs_html += '</div>'
st.markdown(tabs_html, unsafe_allow_html=True)

# Open content area (no gap between tabs and content)
st.markdown('<div class="content-area">', unsafe_allow_html=True)

# Tab 0: Project Information
if st.session_state.current_tab == 0:
    st.markdown('<div class="step-header">Project Information</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        document_title = st.text_input(
            "Document Title *",
            value=st.session_state.form_data.get("document_title", ""),
            placeholder="e.g., Disaster Recovery for Customer Portal",
            help="Enter the main title of your technical design"
        )
        
        document_date = st.date_input(
            "Document Date *",
            value=st.session_state.form_data.get("document_date", date.today()),
            help="Date of document creation"
        )
        
        serial_number = st.text_input(
            "Serial Number *",
            value=st.session_state.form_data.get("serial_number", ""),
            placeholder="e.g., TDA-2026-001",
            help="Unique identifier for this document"
        )
    
    with col2:
        priority = st.selectbox(
            "Priority *",
            options=["Critical", "High", "Medium", "Low"],
            index=["Critical", "High", "Medium", "Low"].index(st.session_state.form_data.get("priority", "High")),
            help="Urgency level of this project"
        )
        
        st.markdown("### Required Fields")
        st.info("All fields marked with * are mandatory")
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            if document_title and serial_number:
                save_form_data({
                    "document_title": document_title,
                    "document_date": document_date.strftime("%m-%d-%Y"),
                    "serial_number": serial_number,
                    "priority": priority
                })
                next_tab()
            else:
                st.error("Please fill in all required fields!")

# Tab 1: Team Members & Sign-off
elif st.session_state.current_tab == 1:
    st.markdown('<div class="step-header">Team Members & Sign-off</div>', unsafe_allow_html=True)
    
    st.markdown("### Project Manager")
    col1, col2 = st.columns(2)
    with col1:
        pm_name = st.text_input("Name *", value=st.session_state.form_data.get("project_manager_name", ""), key="pm_name")
    with col2:
        pm_email = st.text_input("Email *", value=st.session_state.form_data.get("project_manager_email", ""), key="pm_email")
    
    st.markdown("### Design Owner (Architect)")
    col1, col2 = st.columns(2)
    with col1:
        do_name = st.text_input("Name *", value=st.session_state.form_data.get("design_owner_name", ""), key="do_name")
    with col2:
        do_email = st.text_input("Email *", value=st.session_state.form_data.get("design_owner_email", ""), key="do_email")
    
    st.markdown("### Infrastructure / Engineering Lead")
    col1, col2 = st.columns(2)
    with col1:
        infra_name = st.text_input("Name *", value=st.session_state.form_data.get("infrastructure_lead_name", ""), key="infra_name")
    with col2:
        infra_email = st.text_input("Email *", value=st.session_state.form_data.get("infrastructure_lead_email", ""), key="infra_email")
    
    st.markdown("### Cyber Assurance Lead")
    col1, col2 = st.columns(2)
    with col1:
        ca_name = st.text_input("Name *", value=st.session_state.form_data.get("cyber_assurance_lead_name", ""), key="ca_name")
    with col2:
        ca_email = st.text_input("Email *", value=st.session_state.form_data.get("cyber_assurance_lead_email", ""), key="ca_email")
    
    st.markdown("### Cyber Architect")
    col1, col2 = st.columns(2)
    with col1:
        cyber_name = st.text_input("Name *", value=st.session_state.form_data.get("cyber_architect_name", ""), key="cyber_name")
    with col2:
        cyber_email = st.text_input("Email *", value=st.session_state.form_data.get("cyber_architect_email", ""), key="cyber_email")
    
    st.markdown("---")
    st.markdown("### Sign-off Approvals")
    st.info("Indicate whether each approval has been obtained")
    
    col1, col2 = st.columns(2)
    with col1:
        business_approved = st.checkbox(
            "Business Requirements Approved",
            value=st.session_state.form_data.get("business_requirements_approved", False),
            key="business_approved"
        )
        infrastructure_approved = st.checkbox(
            "Infrastructure Design Approved",
            value=st.session_state.form_data.get("infrastructure_design_approved", False),
            key="infrastructure_approved"
        )
    with col2:
        security_approved = st.checkbox(
            "Security Design Approved",
            value=st.session_state.form_data.get("security_design_approved", False),
            key="security_approved"
        )
        assurance_approved = st.checkbox(
            "Assurance Plan Approved",
            value=st.session_state.form_data.get("assurance_plan_approved", False),
            key="assurance_approved"
        )
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            if all([pm_name, pm_email, do_name, do_email, infra_name, infra_email, ca_name, ca_email, cyber_name, cyber_email]):
                save_form_data({
                    "project_manager_name": pm_name,
                    "project_manager_email": pm_email,
                    "design_owner_name": do_name,
                    "design_owner_email": do_email,
                    "infrastructure_lead_name": infra_name,
                    "infrastructure_lead_email": infra_email,
                    "cyber_assurance_lead_name": ca_name,
                    "cyber_assurance_lead_email": ca_email,
                    "cyber_architect_name": cyber_name,
                    "cyber_architect_email": cyber_email,
                    "business_requirements_approved": business_approved,
                    "infrastructure_design_approved": infrastructure_approved,
                    "security_design_approved": security_approved,
                    "assurance_plan_approved": assurance_approved
                })
                next_tab()
            else:
                st.error("Please fill in all team member details!")

# Tab 2: Scope & Requirements
elif st.session_state.current_tab == 2:
    st.markdown('<div class="step-header">Scope & Requirements</div>', unsafe_allow_html=True)
    
    scope_description = st.text_area(
        "Scope Description",
        value=st.session_state.form_data.get("scope_description", ""),
        height=100,
        placeholder="Describe what is in scope and out of scope for this design...",
        help="Explain the scope of the design, what is out of scope, and device status"
    )
    
    st.markdown("### 1.2 Business Requirements")
    business_requirements = st.text_area(
        "Business Requirements / Objectives",
        value=st.session_state.form_data.get("business_requirements", ""),
        height=100,
        placeholder="What objectives are we trying to meet?",
        help="What is the objective from the Recovery Advisory Team?"
    )
    
    rationale_description = st.text_area(
        "Rationale Description",
        value=st.session_state.form_data.get("rationale_description", ""),
        height=100,
        placeholder="Explain the rationale for the approach taken...",
        help="Why this approach was chosen"
    )
    
    st.markdown("### Benefits (Optional)")
    st.info("Add benefits of this solution (one per line)")
    benefits_text = st.text_area(
        "Benefits (one per line)",
        value="\n".join(st.session_state.form_data.get("benefits", [])),
        height=100,
        placeholder="Improved performance\nCost reduction\nBetter security",
        label_visibility="collapsed"
    )
    
    st.markdown("### 4.1 Colt Requirements (Optional)")
    num_colt_reqs = st.number_input("Number of Colt requirements", min_value=0, max_value=20, value=len(st.session_state.form_data.get("colt_requirements", [])), key="num_colt_reqs")
    
    colt_requirements = []
    if num_colt_reqs > 0:
        for i in range(num_colt_reqs):
            with st.expander(f"Colt Requirement {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    requirement = st.text_input(f"Requirement", key=f"colt_req_{i}", placeholder="Requirement title")
                with col2:
                    description = st.text_area(f"Description", key=f"colt_desc_{i}", height=80)
                with col3:
                    note = st.text_input(f"Note", key=f"colt_note_{i}", placeholder="Additional notes")
                if requirement:
                    colt_requirements.append({"requirement": requirement, "description": description, "note": note})
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            benefits = [b.strip() for b in benefits_text.split("\n") if b.strip()]
            save_form_data({
                "scope_description": scope_description,
                "business_requirements": business_requirements,
                "rationale_description": rationale_description,
                "benefits": benefits,
                "colt_requirements": colt_requirements
            })
            next_tab()

# Tab 3: Design & Impact Assessment
elif st.session_state.current_tab == 3:
    st.markdown('<div class="step-header">Design & Impact Assessment</div>', unsafe_allow_html=True)
    
    st.markdown("### Assumptions (Optional)")
    num_assumptions = st.number_input("Number of assumptions", min_value=0, max_value=10, value=len(st.session_state.form_data.get("assumptions_list", [])))
    
    assumptions_list = []
    for i in range(num_assumptions):
        with st.expander(f"Assumption {i+1}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                assumption = st.text_input(f"Title", key=f"assump_title_{i}", value="")
            with col2:
                description = st.text_input(f"Description", key=f"assump_desc_{i}", value="")
            with col3:
                note = st.text_input(f"Note", key=f"assump_note_{i}", value="")
            if assumption:
                assumptions_list.append({"assumption": assumption, "description": description, "note": note})
    
    st.markdown("### Impact Assessments (Optional)")
    num_impacts = st.number_input("Number of impact assessments", min_value=0, max_value=10, value=len(st.session_state.form_data.get("impact_assessments", [])))
    
    impact_assessments = []
    for i in range(num_impacts):
        with st.expander(f"Impact Assessment {i+1}"):
            col1, col2 = st.columns(2)
            with col1:
                category = st.text_input(f"Category", key=f"impact_cat_{i}", placeholder="e.g., Customer Impact")
                scoring = st.selectbox(f"Scoring", ["High", "Medium", "Low"], key=f"impact_score_{i}")
            with col2:
                description = st.text_area(f"Description", key=f"impact_desc_{i}", height=80)
                mitigation = st.text_area(f"Mitigation", key=f"impact_mit_{i}", height=80)
            if category:
                impact_assessments.append({
                    "category": category,
                    "scoring": scoring,
                    "description": description,
                    "mitigation": mitigation
                })
    
    st.markdown("### GCP Services Requirement (Optional)")
    num_gcp_services = st.number_input("Number of GCP services", min_value=0, max_value=20, value=len(st.session_state.form_data.get("gcp_services", [])))
    
    gcp_services = []
    for i in range(num_gcp_services):
        with st.expander(f"GCP Service {i+1}"):
            col1, col2 = st.columns(2)
            with col1:
                environment = st.text_input(f"Environment", key=f"gcp_env_{i}", placeholder="e.g., Sandbox, Production")
                gcp_service = st.text_input(f"GCP Service", key=f"gcp_service_{i}", placeholder="e.g., Service Account, Vertex AI Workbench")
            with col2:
                naming_convention = st.text_area(f"Naming Convention", key=f"gcp_naming_{i}", height=100, placeholder="Service Account Name:\nsbx-colt-<<PROJECT_ID>>@iam.serviceaccount.com")
                config_roles = st.text_area(f"Config - Roles", key=f"gcp_roles_{i}", height=100, placeholder="Purpose: Deploy apps from CI/CD\nRoles:\n- roles/storage.admin\n- roles/iam.serviceAccountUser")
            if gcp_service:
                gcp_services.append({
                    "environment": environment,
                    "gcp_service": gcp_service,
                    "naming_convention": naming_convention,
                    "config_roles": config_roles
            })
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "assumptions_list": assumptions_list,
                "impact_assessments": impact_assessments,
                "gcp_services": gcp_services
            })
            next_tab()

# Tab 4: Infrastructure Elements
elif st.session_state.current_tab == 4:
    st.markdown('<div class="step-header">Infrastructure Elements</div>', unsafe_allow_html=True)
    
    st.info("Add infrastructure elements/dependencies for this design")
    
    num_infra_elements = st.number_input("Number of infrastructure elements", min_value=0, max_value=20, value=len(st.session_state.form_data.get("infrastructure_elements", [])), key="num_infra")
    
    infrastructure_elements = []
    if num_infra_elements > 0:
        for i in range(num_infra_elements):
            with st.expander(f"Infrastructure Element {i+1}"):
                col1, col2 = st.columns(2)
                with col1:
                    element_name = st.text_input(f"Element Name", key=f"infra_name_{i}", placeholder="e.g., Load Balancer, Database Server")
                    element_type = st.text_input(f"Type", key=f"infra_type_{i}", placeholder="Hardware/Software/Network")
                with col2:
                    element_description = st.text_area(f"Description", key=f"infra_desc_{i}", height=80, placeholder="Describe the element and its role")
                    element_dependency = st.text_input(f"Dependencies", key=f"infra_dep_{i}", placeholder="What depends on this?")
                if element_name:
                    infrastructure_elements.append({
                        "name": element_name,
                        "type": element_type,
                        "description": element_description,
                        "dependencies": element_dependency
                    })
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "infrastructure_elements": infrastructure_elements
            })
            next_tab()

# Tab 5: Security & Risks
elif st.session_state.current_tab == 5:
    st.markdown('<div class="step-header">Security & Risks</div>', unsafe_allow_html=True)
    
    st.markdown("### Data Sensitivity")
    col1, col2, col3 = st.columns(3)
    with col1:
        confidentiality_level = st.selectbox("Confidentiality Level", ["High", "Medium", "Low"], key="conf_level")
        confidentiality_desc = st.text_area("Description", key="conf_desc", height=80)
    with col2:
        integrity_level = st.selectbox("Integrity Level", ["High", "Medium", "Low"], key="int_level")
        integrity_desc = st.text_area("Description", key="int_desc", height=80)
    with col3:
        availability_level = st.selectbox("Availability Level", ["High", "Medium", "Low"], key="avail_level")
        availability_desc = st.text_area("Description", key="avail_desc", height=80)
    
    st.markdown("### Controls in Place")
    st.info("Add security controls that are already in place")
    
    num_controls = st.number_input("Number of controls", min_value=0, max_value=15, value=len(st.session_state.form_data.get("controls_in_place", [])), key="num_controls")
    
    controls_in_place = []
    if num_controls > 0:
        for i in range(num_controls):
            with st.expander(f"Control {i+1}"):
                col1, col2 = st.columns(2)
                with col1:
                    control_name = st.text_input(f"Control Name", key=f"control_name_{i}", placeholder="e.g., Firewall, Encryption")
                    control_type = st.selectbox(f"Type", ["Preventive", "Detective", "Corrective"], key=f"control_type_{i}")
                with col2:
                    control_description = st.text_area(f"Description", key=f"control_desc_{i}", height=80)
                if control_name:
                    controls_in_place.append({
                        "name": control_name,
                        "type": control_type,
                        "description": control_description
                    })
    
    st.markdown("### PII Details")
    pii_details = st.text_area(
        "PII Information",
        value=st.session_state.form_data.get("pii_details", ""),
        placeholder="Describe any personally identifiable information involved...",
        height=80
    )
    
    st.markdown("### External Access")
    external_access_details = st.text_area(
        "External Connectivity Details",
        value=st.session_state.form_data.get("external_access_details", ""),
        placeholder="Describe external connectivity requirements...",
        height=80
    )
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "confidentiality_level": confidentiality_level,
                "confidentiality_description": confidentiality_desc,
                "integrity_level": integrity_level,
                "integrity_description": integrity_desc,
                "availability_level": availability_level,
                "availability_description": availability_desc,
                "controls_in_place": controls_in_place,
                "pii_details": pii_details,
                "external_access_details": external_access_details
            })
            next_tab()

# Tab 6: Accounts & Firewall Rules
elif st.session_state.current_tab == 6:
    st.markdown('<div class="step-header">Accounts & Firewall Rules</div>', unsafe_allow_html=True)
    
    st.markdown("### What accounts are required to support this?")
    
    st.markdown("#### AD Accounts Required")
    ad_accounts_text = st.text_area(
        "AD Accounts (one per line)",
        value="\n".join(st.session_state.form_data.get("ad_accounts", [])),
        height=80,
        placeholder="AD\\username1\nAD\\username2",
        key="ad_accounts"
    )
    
    st.markdown("#### Local Windows Servers")
    windows_accounts_text = st.text_area(
        "Local Windows Accounts (one per line)",
        value="\n".join(st.session_state.form_data.get("local_windows_accounts", [])),
        height=80,
        placeholder="server1\\localadmin\nserver2\\svcaccount",
        key="windows_accounts"
    )
    
    st.markdown("#### LDAP Accounts Required")
    ldap_accounts_text = st.text_area(
        "LDAP Accounts (one per line)",
        value="\n".join(st.session_state.form_data.get("ldap_accounts", [])),
        height=80,
        placeholder="uid=user1,ou=users,dc=example,dc=com",
        key="ldap_accounts"
    )
    
    st.markdown("#### Local Linux Accounts Required")
    linux_accounts_text = st.text_area(
        "Local Linux Accounts (one per line)",
        value="\n".join(st.session_state.form_data.get("local_linux_accounts", [])),
        height=80,
        placeholder="root\nservice_account",
        key="linux_accounts"
    )
    
    st.markdown("#### Offline/ SaaS Accounts")
    saas_accounts_text = st.text_area(
        "SaaS/Offline Accounts (one per line)",
        value="\n".join(st.session_state.form_data.get("offline_saas_accounts", [])),
        height=80,
        placeholder="admin@service.com\napi_key_user",
        key="saas_accounts"
    )
    
    st.markdown("### Firewall Rules/Port Requirements")
    
    st.markdown("#### Network Firewall Rules")
    num_net_fw = st.number_input("Number of network firewall rules", min_value=0, max_value=20, value=len(st.session_state.form_data.get("network_firewall_rules", [])), key="num_net_fw")
    
    network_firewall_rules = []
    if num_net_fw > 0:
        for i in range(num_net_fw):
            with st.expander(f"Network Firewall Rule {i+1}"):
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    firewall_for = st.text_input("Firewall For", key=f"nfw_for_{i}", placeholder="VPN Gateway")
                with col2:
                    source = st.text_input("Source", key=f"nfw_src_{i}", placeholder="10.0.0.0/24")
                with col3:
                    destination = st.text_input("Destination", key=f"nfw_dst_{i}", placeholder="192.168.1.0/24")
                with col4:
                    port = st.text_input("Port", key=f"nfw_port_{i}", placeholder="443")
                with col5:
                    action = st.selectbox("Action", ["Allow", "Deny"], key=f"nfw_action_{i}")
                if firewall_for and source:
                    network_firewall_rules.append({
                        "firewall_for": firewall_for,
                        "source": source,
                        "destination": destination,
                        "port": port,
                        "action": action
                    })
    
    st.markdown("#### Host Based Firewall Rules")
    num_host_fw = st.number_input("Number of host firewall rules", min_value=0, max_value=20, value=len(st.session_state.form_data.get("host_firewall_rules", [])), key="num_host_fw")
    
    host_firewall_rules = []
    if num_host_fw > 0:
        for i in range(num_host_fw):
            with st.expander(f"Host Firewall Rule {i+1}"):
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    host = st.text_input("Host", key=f"hfw_host_{i}", placeholder="server.example.com")
                with col2:
                    direction = st.selectbox("Direction", ["Inbound", "Outbound"], key=f"hfw_dir_{i}")
                with col3:
                    destination = st.text_input("Destination", key=f"hfw_dst_{i}", placeholder="Any")
                with col4:
                    port = st.text_input("Port", key=f"hfw_port_{i}", placeholder="22")
                with col5:
                    action = st.selectbox("Action", ["Allow", "Deny"], key=f"hfw_action_{i}")
                if host:
                    host_firewall_rules.append({
                        "host": host,
                        "direction": direction,
                        "destination": destination,
                        "port": port,
                        "action": action
                    })
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            ad_accounts = [a.strip() for a in ad_accounts_text.split("\n") if a.strip()]
            windows_accounts = [a.strip() for a in windows_accounts_text.split("\n") if a.strip()]
            ldap_accounts = [a.strip() for a in ldap_accounts_text.split("\n") if a.strip()]
            linux_accounts = [a.strip() for a in linux_accounts_text.split("\n") if a.strip()]
            saas_accounts = [a.strip() for a in saas_accounts_text.split("\n") if a.strip()]
            
            save_form_data({
                "ad_accounts": ad_accounts,
                "local_windows_accounts": windows_accounts,
                "ldap_accounts": ldap_accounts,
                "local_linux_accounts": linux_accounts,
                "offline_saas_accounts": saas_accounts,
                "network_firewall_rules": network_firewall_rules,
                "host_firewall_rules": host_firewall_rules
            })
            next_tab()

# Tab 7: Security Logging
elif st.session_state.current_tab == 7:
    st.markdown('<div class="step-header">Security Logging</div>', unsafe_allow_html=True)
    
    st.markdown("### Host Based Detection Tools")
    num_detection_tools = st.number_input("Number of detection tools", min_value=0, max_value=15, value=len(st.session_state.form_data.get("host_detection_tools", [])), key="num_detection")
    
    host_detection_tools = []
    if num_detection_tools > 0:
        for i in range(num_detection_tools):
            with st.expander(f"Detection Tool {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    host = st.text_input("Host", key=f"det_host_{i}", placeholder="server.example.com")
                with col2:
                    tooling = st.text_input("Tooling", key=f"det_tool_{i}", placeholder="e.g., CrowdStrike, Splunk")
                with col3:
                    comments = st.text_area("Comments", key=f"det_comm_{i}", height=80)
                if host:
                    host_detection_tools.append({"host": host, "tooling": tooling, "comments": comments})
    
    st.markdown("### Host Logs and Events")
    num_host_logs = st.number_input("Number of host logs", min_value=0, max_value=15, value=len(st.session_state.form_data.get("host_logs", [])), key="num_logs")
    
    host_logs = []
    if num_host_logs > 0:
        for i in range(num_host_logs):
            with st.expander(f"Host Log {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    host = st.text_input("Host", key=f"log_host_{i}", placeholder="server.example.com")
                with col2:
                    event_logged = st.text_input("Event Logged", key=f"log_event_{i}", placeholder="Login attempts, File access")
                with col3:
                    comments = st.text_area("Comments", key=f"log_comm_{i}", height=80)
                if host:
                    host_logs.append({"host": host, "event_logged": event_logged, "comments": comments})
    
    st.markdown("### Network Detection")
    num_network_det = st.number_input("Number of network detection", min_value=0, max_value=15, value=len(st.session_state.form_data.get("network_detection", [])), key="num_net_det")
    
    network_detection = []
    if num_network_det > 0:
        for i in range(num_network_det):
            with st.expander(f"Network Detection {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    subnet = st.text_input("Subnet", key=f"net_subnet_{i}", placeholder="192.168.1.0/24")
                with col2:
                    device_monitoring = st.text_input("Device Monitoring", key=f"net_device_{i}", placeholder="IDS/IPS")
                with col3:
                    comments = st.text_area("Comments", key=f"net_comm_{i}", height=80)
                if subnet:
                    network_detection.append({"subnet": subnet, "device_monitoring": device_monitoring, "comments": comments})
    
    st.markdown("### Build Standard")
    build_standard = st.text_area(
        "Build Standard",
        value=st.session_state.form_data.get("build_standard", ""),
        height=100,
        placeholder="Describe the build standard to be followed..."
    )
    
    st.markdown("### Vulnerability Management")
    num_vuln_tools = st.number_input("Number of vulnerability tools", min_value=0, max_value=15, value=len(st.session_state.form_data.get("vulnerability_tools", [])), key="num_vuln")
    
    vulnerability_tools = []
    if num_vuln_tools > 0:
        for i in range(num_vuln_tools):
            with st.expander(f"Vulnerability Tool {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    host = st.text_input("Host", key=f"vuln_host_{i}", placeholder="server.example.com")
                with col2:
                    tooling = st.text_input("Tooling", key=f"vuln_tool_{i}", placeholder="e.g., Nessus, Qualys")
                with col3:
                    comments = st.text_area("Comments", key=f"vuln_comm_{i}", height=80)
                if host:
                    vulnerability_tools.append({"host": host, "tooling": tooling, "comments": comments})
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "host_detection_tools": host_detection_tools,
                "host_logs": host_logs,
                "network_detection": network_detection,
                "build_standard": build_standard,
                "vulnerability_tools": vulnerability_tools
            })
            next_tab()

# Tab 8: Assurance & Limitations
elif st.session_state.current_tab == 8:
    st.markdown('<div class="step-header">Assurance & Limitations</div>', unsafe_allow_html=True)
    
    st.markdown("### What are the assurance requirements prior to go live?")
    st.info("This does not need to be a full test plan")
    
    num_assurance = st.number_input("Number of assurance requirements", min_value=0, max_value=15, value=len(st.session_state.form_data.get("assurance_requirements", [])), key="num_assurance")
    
    assurance_requirements = []
    if num_assurance > 0:
        for i in range(num_assurance):
            with st.expander(f"Assurance Requirement {i+1}"):
                col1, col2 = st.columns(2)
                with col1:
                    process = st.text_area("Process", key=f"assur_proc_{i}", height=100, placeholder="e.g., Perform vulnerability scan")
                with col2:
                    evidence = st.text_area("Evidence Expected", key=f"assur_evid_{i}", height=100, placeholder="Screenshots, reports, test results")
                if process:
                    assurance_requirements.append({"process": process, "evidence_expected": evidence})
    
    st.markdown("### Limitations of this proposal and alternatives considered")
    
    alternatives_considered = st.text_area(
        "What are other options considered?",
        value=st.session_state.form_data.get("alternatives_considered", ""),
        height=100,
        placeholder="Describe alternative approaches that were considered..."
    )
    
    solution_type = st.text_area(
        "Solution Type: Tactical/Short-term or Strategic/Long-term?",
        value=st.session_state.form_data.get("solution_type", ""),
        height=80,
        placeholder="Describe whether this is tactical or strategic..."
    )
    
    st.markdown("### What will we have to clean up in the future?")
    technical_debt = st.text_area(
        "Technical Debt & Temporary Workarounds",
        value=st.session_state.form_data.get("technical_debt", ""),
        height=100,
        placeholder="Outline any technical debt or temporary workarounds..."
    )
    
    st.markdown("### Ask from TDA?")
    tda_ask_summary = st.text_area(
        "TDA Ask Summary",
        value=st.session_state.form_data.get("tda_ask_summary", ""),
        height=100,
        placeholder="Summarise approvals, choices, access to resources/budget, acceptance of risk..."
    )
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "assurance_requirements": assurance_requirements,
                "alternatives_considered": alternatives_considered,
                "solution_type": solution_type,
                "technical_debt": technical_debt,
                "tda_ask_summary": tda_ask_summary
            })
            next_tab()

# Tab 9: CAB & Implementation
elif st.session_state.current_tab == 9:
    st.markdown('<div class="step-header">CAB & Implementation</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        change_type = st.selectbox(
            "Change Type",
            ["Standard", "Normal", "Expedited", "Emergency"],
            index=0
        )
        
        planned_start_date = st.date_input(
            "Planned Start Date",
            value=date.today()
        )
    
    with col2:
        change_description = st.text_area(
            "Change Description",
            height=100,
            placeholder="Describe the change to be implemented..."
        )
        
        planned_end_date = st.date_input(
            "Planned End Date",
            value=date.today()
        )
    
    st.markdown("### Affected Services / Applications")
    num_affected = st.number_input("Number of affected services", min_value=0, max_value=20, value=len(st.session_state.form_data.get("affected_services", [])), key="num_affected")
    
    affected_services = []
    if num_affected > 0:
        for i in range(num_affected):
            with st.expander(f"Affected Service {i+1}"):
                col1, col2 = st.columns(2)
                with col1:
                    element = st.text_input("Infrastructure Element", key=f"aff_elem_{i}", placeholder="Server name, IP address")
                with col2:
                    impact = st.text_area("Change Impact", key=f"aff_impact_{i}", height=80, placeholder="Describe the impact")
                if element:
                    affected_services.append({"infrastructure_element": element, "change_impact": impact})
    
    st.markdown("### Implementation Schedule")
    implementation_schedule = st.text_area(
        "Implementation Schedule",
        value=st.session_state.form_data.get("implementation_schedule", ""),
        height=100,
        placeholder="Provide detailed schedule with dates, timelines, responsible parties..."
    )
    
    st.markdown("### Resources Required")
    num_resources = st.number_input("Number of resources", min_value=0, max_value=20, value=len(st.session_state.form_data.get("implementation_resources", [])), key="num_resources")
    
    implementation_resources = []
    if num_resources > 0:
        for i in range(num_resources):
            with st.expander(f"Resource {i+1}"):
                col1, col2 = st.columns(2)
                with col1:
                    resource = st.text_input("Resource", key=f"res_name_{i}", placeholder="Person/Tool/Budget item")
                with col2:
                    role = st.text_area("Role in Implementation", key=f"res_role_{i}", height=80)
                if resource:
                    implementation_resources.append({"resource": resource, "role_in_implementation": role})
    
    st.markdown("### Communication Plan")
    communication_plan = st.text_area(
        "Communication Plan",
        value=st.session_state.form_data.get("communication_plan", ""),
        height=100,
        placeholder="Describe how stakeholders will be informed before, during, and after..."
    )
    
    st.markdown("### Rollback Plan")
    rollback_plan = st.text_area(
        "Rollback Plan",
        value=st.session_state.form_data.get("rollback_plan", ""),
        height=100,
        placeholder="Describe plan to revert if change fails..."
    )
    
    st.markdown("### Testing Plan")
    testing_plan = st.text_area(
        "Testing Plan",
        value=st.session_state.form_data.get("testing_plan", ""),
        height=100,
        placeholder="Outline testing strategy to validate change..."
    )
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "change_type": change_type,
                "change_description": change_description,
                "planned_start_date": planned_start_date.strftime("%Y-%m-%d"),
                "planned_end_date": planned_end_date.strftime("%Y-%m-%d"),
                "affected_services": affected_services,
                "implementation_schedule": implementation_schedule,
                "implementation_resources": implementation_resources,
                "communication_plan": communication_plan,
                "rollback_plan": rollback_plan,
                "testing_plan": testing_plan
            })
            next_tab()

# Tab 10: Costs & Risks
elif st.session_state.current_tab == 10:
    st.markdown('<div class="step-header">Costs & Risks</div>', unsafe_allow_html=True)
    
    st.markdown("### Costs")
    st.info("Are there any significant costs involved (people/process/technology)?")
    
    num_costs = st.number_input("Number of cost items", min_value=0, max_value=20, value=len(st.session_state.form_data.get("cost_breakdown", [])), key="num_costs")
    
    cost_breakdown = []
    if num_costs > 0:
        for i in range(num_costs):
            with st.expander(f"Cost Item {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    cost_object = st.text_input("Cost Object", key=f"cost_obj_{i}", placeholder="e.g., Software License")
                with col2:
                    monthly_cost = st.text_input("Anticipated Monthly Cost", key=f"cost_monthly_{i}", placeholder="$1,000")
                with col3:
                    annual_cost = st.text_input("Anticipated Annual Cost", key=f"cost_annual_{i}", placeholder="$12,000")
                if cost_object:
                    cost_breakdown.append({
                        "cost_object": cost_object,
                        "anticipated_monthly_cost": monthly_cost,
                        "anticipated_annual_cost": annual_cost
                    })
    
    st.markdown("### Risks & Dependencies")
    
    risks_dependencies_description = st.text_area(
        "Overall Risks & Dependencies Description",
        value=st.session_state.form_data.get("risks_dependencies_description", ""),
        height=100,
        placeholder="Provide overview of risks and dependencies..."
    )
    
    st.markdown("#### Implementation Risks")
    num_risks = st.number_input("Number of implementation risks", min_value=0, max_value=15, value=len(st.session_state.form_data.get("implementation_risks", [])), key="num_risks")
    
    implementation_risks = []
    if num_risks > 0:
        for i in range(num_risks):
            with st.expander(f"Risk {i+1}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    risk = st.text_area("Risk Description", key=f"risk_desc_{i}", height=80)
                with col2:
                    likelihood = st.selectbox("Likelihood", ["High", "Medium", "Low"], key=f"risk_like_{i}")
                with col3:
                    mitigation = st.text_area("Mitigation Strategy", key=f"risk_mit_{i}", height=80)
                if risk:
                    implementation_risks.append({"risk": risk, "likelihood": likelihood, "mitigation": mitigation})
    
    st.markdown("#### Dependencies")
    num_deps = st.number_input("Number of dependencies", min_value=0, max_value=15, value=len(st.session_state.form_data.get("implementation_dependencies", [])), key="num_deps")
    
    implementation_dependencies = []
    if num_deps > 0:
        for i in range(num_deps):
            with st.expander(f"Dependency {i+1}"):
                col1, col2 = st.columns(2)
                with col1:
                    dependency = st.text_area("Dependency Description", key=f"dep_desc_{i}", height=80)
                with col2:
                    resolution = st.text_area("Resolution Strategy", key=f"dep_res_{i}", height=80)
                if dependency:
                    implementation_dependencies.append({"dependency": dependency, "resolution_strategy": resolution})
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            save_form_data({
                "cost_breakdown": cost_breakdown,
                "risks_dependencies_description": risks_dependencies_description,
                "implementation_risks": implementation_risks,
                "implementation_dependencies": implementation_dependencies
            })
            next_tab()

# Tab 11: Design Diagram Upload
elif st.session_state.current_tab == 11:
    st.markdown('<div class="step-header">Upload Design Diagram</div>', unsafe_allow_html=True)
    
    st.info("Upload your architecture or design diagram (PNG, JPG, JPEG, GIF, BMP)")
    
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=["png", "jpg", "jpeg", "gif", "bmp"],
        help="Upload a diagram that will be inserted in Section 4 of the document"
    )
    
    if uploaded_file is not None:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.image(uploaded_file, caption="Preview", use_container_width=True)
        with col2:
            st.markdown("### File Info")
            st.write(f"**Name:** {uploaded_file.name}")
            st.write(f"**Type:** {uploaded_file.type}")
            st.write(f"**Size:** {uploaded_file.size / 1024:.2f} KB")
        
        if st.button("Upload to Server", type="primary", use_container_width=True):
            with st.spinner("Uploading..."):
                success, result = upload_diagram(uploaded_file)
                if success:
                    st.session_state.uploaded_diagram = result
                    st.success("Diagram uploaded successfully!")
                    st.json(result)
                else:
                    st.error(f"Upload failed: {result}")
    
    if st.session_state.uploaded_diagram:
        st.success("Diagram is ready to be included in the document")
    else:
        st.warning("No diagram uploaded. Document will show a placeholder.")
    
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    with col3:
        if st.button("Next", type="primary", use_container_width=True):
            next_tab()

# Tab 12: Review & Generate
elif st.session_state.current_tab == 12:
    st.markdown('<div class="step-header">Review & Generate Document</div>', unsafe_allow_html=True)
    
    st.markdown("### Document Summary")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Project Information:**")
        st.write(f"- **Title:** {st.session_state.form_data.get('document_title', 'N/A')}")
        st.write(f"- **Serial:** {st.session_state.form_data.get('serial_number', 'N/A')}")
        st.write(f"- **Priority:** {st.session_state.form_data.get('priority', 'N/A')}")
        st.write(f"- **Date:** {st.session_state.form_data.get('document_date', 'N/A')}")
    
    with col2:
        st.markdown("**Team Members:**")
        st.write(f"- **PM:** {st.session_state.form_data.get('project_manager_name', 'N/A')}")
        st.write(f"- **Design Owner:** {st.session_state.form_data.get('design_owner_name', 'N/A')}")
        st.write(f"- **Infra Lead:** {st.session_state.form_data.get('infrastructure_lead_name', 'N/A')}")
        st.write(f"- **Diagram:** {'Uploaded' if st.session_state.uploaded_diagram else 'Not uploaded'}")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("Back", use_container_width=True):
            prev_tab()
    
    with col3:
        if st.button("Generate Document", type="primary", use_container_width=True):
            with st.spinner("Generating document... Please wait..."):
                success, result = generate_document(st.session_state.form_data)
                
                if success:
                    st.success("Document generated successfully!")
                    
                    # Provide download button
                    filename = f"TDA_CAB_{st.session_state.form_data.get('serial_number', 'document')}_{date.today().strftime('%Y%m%d')}.docx"
                    st.download_button(
                        label="Download Document",
                        data=result,
                        file_name=filename,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
                    
                    st.info("You can now download your TDA & CAB document!")
                else:
                    st.error(f"Generation failed: {result}")

# Close content area and wrapper divs
st.markdown('</div></div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "TDA & CAB Document Generator | Powered by FastAPI & Streamlit"
    "</div>",
    unsafe_allow_html=True
)