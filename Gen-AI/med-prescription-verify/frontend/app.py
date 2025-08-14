import streamlit as st
import requests
import json
import pandas as pd
from io import StringIO
import PyPDF2
import io
import os

# Page configuration
st.set_page_config(
    page_title="Medicine Prescription Verification System",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS
st.markdown("""
<style>
/* ---- CSS content omitted for brevity, keep yours as is ---- */
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown("""
<div class="main-header">
    <h1>💊 Medicine Prescription Verification System</h1>
    <p>Verify prescriptions, check interactions, and get safety information</p>
</div>
""", unsafe_allow_html=True)


def extract_text_from_file(uploaded_file):
    """Extract text from PDF and text files"""
    try:
        file_extension = uploaded_file.name.lower().split('.')[-1]

        if file_extension == 'pdf':
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            if not text.strip():
                st.warning("⚠️ PDF appears to contain no selectable text. It might be a scanned image.")
                st.info("💡 Try using text input mode or ensure the PDF has selectable text.")
                return None, "PDF (No text)"

            return text.strip(), "PDF"

        elif file_extension == 'txt':
            try:
                text = uploaded_file.read().decode('utf-8')
            except UnicodeDecodeError:
                try:
                    uploaded_file.seek(0)
                    text = uploaded_file.read().decode('latin-1')
                except:
                    st.error("❌ Unable to read text file. Encoding issues detected.")
                    return None, "Text File (Encoding Error)"

            if not text.strip():
                st.warning("⚠️ Text file appears to be empty.")
                return None, "Text File (Empty)"

            return text.strip(), "Text File"

        else:
            st.error(f"❌ Unsupported file type: {file_extension}")
            st.info("✅ Supported formats: PDF, TXT")
            return None, None

    except Exception as e:
        st.error(f"❌ Error processing file: {str(e)}")
        st.warning("💡 Try using text input mode instead.")
        return None, None


def display_results(result, original_text):
    """Display verification results"""
    if 'processing_summary' in result:
        summary = result['processing_summary']
        st.header("📊 Processing Summary")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Medicines Found", summary.get('medicines_found', 0))
        with col2:
            st.metric("Interactions Found", summary.get('interactions_found', 0))
        with col3:
            st.metric("Processing Time", f"{summary.get('processing_time_ms', 0)}ms")

    if 'extracted_text' in result:
        st.header("📝 Extracted Information")
        st.text_area("Processed text:", result['extracted_text'], height=100, disabled=True)

    if 'medicines' in result and result['medicines']:
        st.header("💊 Medicines Detected")
        for medicine in result['medicines']:
            with st.expander(f"💊 {medicine['name']} - {medicine['dosage']}", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**Medicine:** {medicine['name']}")
                    st.markdown(f"**Dosage:** {medicine['dosage']}")
                    st.markdown(f"**Side Effects:** {medicine['side_effects']}")
                    st.markdown(f"**Warnings:** {medicine['warnings']}")
                with col2:
                    st.markdown(f"**Age Restriction:** {medicine['age_restriction']}")
                    st.markdown(f"**Interactions:** {', '.join(medicine['interactions']) if medicine['interactions'] else 'None'}")
                    st.markdown(f"**Alternatives:** {', '.join(medicine['alternatives']) if medicine['alternatives'] else 'None'}")

    if 'interactions' in result and result['interactions']:
        st.header("⚠️ Drug Interactions")
        for interaction in result['interactions']:
            st.markdown(f"""
            <div class="interaction-warning">
                <h4>⚠️ {interaction['drug1']} + {interaction['drug2']}</h4>
                <p><strong>Severity:</strong> {interaction['severity']}</p>
                <p><strong>Description:</strong> {interaction['description']}</p>
                <p><strong>Recommendation:</strong> {interaction['recommendation']}</p>
            </div>
            """, unsafe_allow_html=True)

    if 'alternatives' in result and result['alternatives']:
        st.header("🔄 Alternative Medicines")
        for alt in result['alternatives']:
            st.markdown(f"""
            <div class="medicine-card">
                <h4>💊 {alt['name']}</h4>
                <p><strong>Reason:</strong> {alt['reason']}</p>
                <p><strong>Dosage:</strong> {alt['dosage']}</p>
                <p><strong>Notes:</strong> {alt['notes']}</p>
            </div>
            """, unsafe_allow_html=True)

    if 'safety_info' in result:
        st.header("🛡️ Safety Information")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            <div class="safety-tips">
                <h4>🔒 Safety Tips</h4>
                <ul>
                    <li>Take medicines exactly as prescribed</li>
                    <li>Don't skip doses or double up</li>
                    <li>Store medicines properly</li>
                    <li>Check expiration dates</li>
                    <li>Keep medicines out of reach of children</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="home-remedies">
                <h4>🏠 Home Care</h4>
                <ul>
                    <li>Rest when needed</li>
                    <li>Stay hydrated</li>
                    <li>Eat a balanced diet</li>
                    <li>Monitor for side effects</li>
                    <li>Contact doctor if concerned</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

    if 'age_dosage_warnings' in result and result['age_dosage_warnings']:
        st.header("⚠️ Age & Dosage Warnings")
        for warning in result['age_dosage_warnings']:
            st.warning(f"**{warning['type']}:** {warning['message']}")

    if 'medicines' not in result or not result['medicines']:
        st.warning("""
        **No medicines detected in the prescription.**
        
        **Possible reasons:**
        - Medicine names not recognized
        - Text format unclear
        - File processing issues
        
        **Solutions:**
        - Check spelling of medicine names
        - Use text input mode for clarity
        - Ensure file has readable text content
        """)


# Sidebar
with st.sidebar:
    st.header("📋 Input Options")
    input_method = st.radio("Choose input method:", ["📝 Text Input", "📄 File Upload"])
    st.markdown("---")
    st.header("💡 Tips for Best Results")

    if input_method == "📝 Text Input":
        st.markdown("""
        **Text Input Tips:**
        - Include medicine names clearly
        - Specify dosages (e.g., 500mg, 10ml)
        - Mention frequency (daily, twice daily)
        - Include any special instructions
        """)
    else:
        st.markdown("""
        **File Upload Tips:**
        - **PDF**: Ensure text is selectable (not scanned images)
        - **Text**: Plain text files work well
        - **All formats**: Ensure good text quality and readability
        """)

    st.markdown("---")
    st.header("🔧 Troubleshooting")
    st.markdown("""
    **Common Issues:**
    - **No medicines detected**: Check spelling and format
    - **File not working**: Try different file format
    - **Poor results**: Use text input mode as backup
    """)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.header("📋 Prescription Input")

    if input_method == "📝 Text Input":
        prescription_text = st.text_area(
            "Enter prescription details:",
            height=200,
            placeholder="Example:\nAmoxicillin 500mg - Take twice daily\nIbuprofen 400mg - Take every 6 hours as needed"
        )

        if st.button("🔍 Verify Prescription", type="primary"):
            if prescription_text.strip():
                with st.spinner("Analyzing prescription..."):
                    response = requests.post(
                        "http://localhost:8000/verify_prescription",
                        json={"text": prescription_text}
                    )
                    if response.status_code == 200:
                        result = response.json()
                        display_results(result, prescription_text)
                    else:
                        st.error(f"Error: {response.status_code}")
                        st.error(response.text)
            else:
                st.warning("Please enter prescription details.")

    else:
        uploaded_file = st.file_uploader(
            "Upload prescription file:",
            type=['pdf', 'txt'],
            help="Upload PDF or text file with prescription details"
        )

        if uploaded_file is not None:
            try:
                extracted_text, file_type = extract_text_from_file(uploaded_file)
                if extracted_text and extracted_text.strip():
                    st.success(f"✅ {file_type} processed successfully!")
                    st.text_area("Extracted text:", extracted_text, height=150, disabled=True)
                    if st.button("🔍 Verify Prescription", type="primary"):
                        with st.spinner("Analyzing prescription..."):
                            response = requests.post(
                                "http://localhost:8000/verify_prescription",
                                json={"text": extracted_text}
                            )
                            if response.status_code == 200:
                                result = response.json()
                                display_results(result, extracted_text)
                            else:
                                st.error(f"Error: {response.status_code}")
                                st.error(response.text)
                else:
                    st.error("❌ No text could be extracted from the file.")
                    st.warning("""
                    **Possible reasons:**
                    - File contains scanned images (not text)
                    - File is password protected
                    - File has no readable text content
                    """)
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
                st.warning("Try using text input mode instead.")

# Footer
st.markdown("""
<div class="footer">
    <p>💊 Medicine Prescription Verification System | Built with Streamlit & FastAPI</p>
    <p><small>⚠️ This system is for educational purposes only. Always consult healthcare professionals for medical advice.</small></p>
</div>
""", unsafe_allow_html=True)
