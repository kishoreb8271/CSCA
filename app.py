import streamlit as st
import json
import io

# Load Data - Ensure 'controls.json' is in the same directory
try:
    with open('controls.json') as f:
        control_library = json.load(f)
except FileNotFoundError:
    st.error("Error: 'controls.json' not found. Please ensure the file exists.")
    st.stop()

st.set_page_config(page_title="Cyber Security Control Assessment", layout="wide")
st.title("🛡️ Cloud Security Assessment Automation")

# --- NAVIGATION: SIDEBAR ---
st.sidebar.header("Step 1: Scoping")
selected_assets = st.sidebar.multiselect(
    "Select assets in your deployment:",
    options=list(control_library.keys())
)

# --- MAIN PANEL: QUESTIONNAIRE ---
responses = {}

if selected_assets:
    st.header("Step 2: Control Questionnaire")
    
    for asset in selected_assets:
        with st.expander(f"Security Controls for {asset}", expanded=True):
            for item in control_library[asset]:
                st.subheader(f"Control {item['id']}")
                
                # Using a container for better styling
                with st.container():
                    st.info(f"**Attribute:** {item['attribute']}")
                    
                    # 1. Status Selection
                    status = st.radio(
                        item['question'], 
                        ["YES", "NO", "N/A"], 
                        key=f"status_{item['id']}"
                    )
                    
                    # 2. File Upload Logic (Only shows if status is YES)
                    uploaded_file = None
                    if status == "YES":
                        st.markdown(f"📎 **Required Artifact:** {item['artifact_required']}")
                        uploaded_file = st.file_uploader(
                            f"Upload artifact for {item['id']}", 
                            type=['pdf', 'png', 'jpg', 'json', 'txt'],
                            key=f"file_{item['id']}"
                        )
                        if uploaded_file:
                            st.success(f"File '{uploaded_file.name}' uploaded successfully!")

                    # 3. Comments/Details
                    comment = st.text_area(
                        "Implementation Details / Artifact Link", 
                        key=f"comment_{item['id']}"
                    )
                    
                    # Store data in the responses dictionary
                    responses[item['id']] = {
                        "asset": asset,
                        "status": status,
                        "comment": comment,
                        "artifact_name": item['artifact_required'],
                        "uploaded_file": uploaded_file, # Stores the UploadedFile object
                        "remediation": item['remediation']
                    }
                st.divider()

    # --- STEP 3: VALIDATION & REPORTING ---
    if st.button("Generate Summary Review Report"):
        st.header("Step 3: Review & Gaps")
        
        # Logic to find Gaps and Uploads
        gaps = [k for k, v in responses.items() if v['status'] == "NO"]
        uploads_missing = [k for k, v in responses.items() if v['status'] == "YES" and v['uploaded_file'] is None]
        
        # Display Summary Cards
        col1, col2, col3 = st.columns(3)
        col1.success(f"Passed: {len(responses)-len(gaps)}")
        col2.error(f"Gaps Identified: {len(gaps)}")
        col3.warning(f"Pending Uploads: {len(uploads_missing)}")

        # List Artifacts and Gaps
        st.subheader("Action Items")
        for k, v in responses.items():
            if v['status'] == "YES":
                if v['uploaded_file']:
                    st.write(f"✅ **{k}**: Artifact '{v['uploaded_file'].name}' received.")
                else:
                    st.error(f"⚠️ **{k}**: Missing required file: {v['artifact_name']}")
            elif v['status'] == "NO":
                st.warning(f"❌ **{k} GAP**: {v['remediation']}")

else:
    st.info("Please select the assets (S3, DB, etc.) in the sidebar to load the questionnaire.")