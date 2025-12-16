import streamlit as st
from openai import AzureOpenAI
import fitz  # PyMuPDF for PDF reading
import json
import os
from PIL import Image
import pytesseract
from dotenv import load_dotenv

# --- Tesseract Configuration ---
# If Tesseract is not in your PATH, include the following line.
# You may need to change the path to where you installed Tesseract.
# For Windows, the path is usually similar to the one below.
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Load environment variables from .env file
load_dotenv()

# Enable wide mode
st.set_page_config(layout="wide")

# 🔑 Azure OpenAI Credentials from environment variables
endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
api_key = os.getenv("AZURE_OPENAI_API_KEY")
api_version = os.getenv("AZURE_OPENAI_API_VERSION")

# Initialize Azure client
client = AzureOpenAI(
    api_version=api_version,
    azure_endpoint=endpoint,
    api_key=api_key,
)

# --- OCR Function ---
def get_text_from_image(image_file):
    """Extract text from various file types (images, PDFs) using OCR."""
    text = ""
    file_bytes = image_file.read()
    
    if image_file.type == "application/pdf":
        # Use PyMuPDF to render PDF pages as images and then OCR them
        pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page_num in range(len(pdf_doc)):
            page = pdf_doc.load_page(page_num)
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text += pytesseract.image_to_string(img) + "\n"
        pdf_doc.close()
    else:
        # Handle image files
        img = Image.open(image_file)
        text = pytesseract.image_to_string(img)
        
    return text

# --- Keyword Check ---
def is_medical_report(text):
    keywords = [
        "diagnosis", "treatment", "symptom", "prescription", "patient", "doctor",
        "medicine", "clinical", "hospital", "disease", "procedure", "therapy",
        "blood", "scan", "x-ray", "MRI", "CT", "surgery", "report", "discharge",
        "ward", "consultation", "medical history", "complaint", "findings",
        "investigation", "laboratory", "pathology", "radiology", "medication",
        "follow-up", "prognosis", "assessment", "plan", "referral"
    ]
    found = sum(1 for kw in keywords if kw.lower() in text.lower())
    return found >= 4  # Require at least 4 keywords for higher confidence

# --- Sidebar Navigation ---
st.sidebar.title("⚕️ Medical AI Assistant")
app_mode = st.sidebar.selectbox(
    "Choose the tool",
    ["Medical Report Summarizer", "Prescription Analyzer"]
)

# --- Main App Logic ---
if app_mode == "Medical Report Summarizer":
    st.title("🧾 Medical Report Summarizer")
    uploaded_file = st.file_uploader("📤 Upload a PDF medical report", type=["pdf"])

    if uploaded_file:
        # Extract text from PDF
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        pdf_text = ""
        for page in doc:
            pdf_text += page.get_text("text")

        st.success("📄 Report Uploaded Successfully!")

        # Medical keyword check
        if not is_medical_report(pdf_text):
            st.error("❌ This PDF does not appear to be a medical report. Please upload a valid medical report.")
            st.stop()

        if st.button("🔍 Analyze Report"):
            with st.spinner("🤖 Analyzing with AI..."):
                prompt = f"""
                You are a medical assistant.
                Summarize the following medical report and provide key predictions based on the findings.
                Return the result strictly in JSON format with two keys:
                "summary" (numbered bullet points starting from 1) and "predictions" (numbered bullet points starting from 1).

                Report:
                {pdf_text}
                """

                response = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": "You are a helpful medical assistant that provides structured JSON output."},
                        {"role": "user", "content": prompt}
                    ],
                    max_completion_tokens=800,
                    temperature=0.6,
                    model=deployment,
                    response_format={"type": "json_object"},
                )

                llm_output = response.choices[0].message.content.strip()

            try:
                # Clean the output to extract only the JSON part
                if "```json" in llm_output:
                    llm_output = llm_output.split("```json")[1].split("```")[0]
                
                start_index = llm_output.find('{')
                end_index = llm_output.rfind('}')
                if start_index != -1 and end_index != -1:
                    llm_output = llm_output[start_index:end_index+1]

                parsed = json.loads(llm_output)
                st.success("✅ Analysis Complete!")

                st.subheader("📊 Medical Summary")
                summary = parsed.get("summary", [])
                summary_clean = [item.lstrip("0123456789. ").strip() for item in summary]
                st.table({"Summary": summary_clean})

                st.subheader("🔮 Predictions")
                predictions = parsed.get("predictions", [])
                predictions_clean = [item.lstrip("0123456789. ").strip() for item in predictions]
                st.table({"Predictions": predictions_clean})

                json_str = json.dumps(parsed, indent=4)
                st.download_button(
                    label="📥 Download JSON Report",
                    data=json_str,
                    file_name="medical_summary.json",
                    mime="application/json"
                )

                if summary_clean:
                    st.info(f"💡 Key Insight: {summary_clean[0]}")

            except Exception as e:
                st.error("⚠️ AI did not return valid JSON. Showing raw output:")
                st.write(llm_output)

elif app_mode == "Prescription Analyzer":
    st.title("💊 Prescription Analyzer")

    # Create columns for layout
    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "📤 Upload a prescription (Image or PDF)",
            type=["pdf", "png", "jpg", "jpeg"]
        )

    if uploaded_file:
        # Display the uploaded image/PDF preview in the right column
        with col2:
            st.subheader("Prescription Preview")
            if uploaded_file.type == "application/pdf":
                # For PDFs, render the first page as an image
                file_bytes = uploaded_file.getvalue()
                pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
                page = pdf_doc.load_page(0)  # Get the first page
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                st.image(img, use_column_width=True)
                pdf_doc.close()
                uploaded_file.seek(0) # Reset file pointer after reading
            else:
                st.image(uploaded_file, use_column_width=True)

        # Continue with the analysis in the left column
        with col1:
            extracted_text = get_text_from_image(uploaded_file)
            st.success("📄 Prescription Read Successfully!")

            if st.button("🔬 Analyze Prescription"):
                with st.spinner("🤖 Analyzing with AI..."):
                    prompt = f"""
                    You are an expert medical assistant. From the following prescription text, extract patient details and medication information.
                    Return the result strictly in JSON format with two top-level keys: "patient_details" and "medication_details".

                    1.  For "patient_details", extract the patient's "name", "age", and "gender" from the text. Specifically look for patterns like "Name: ..." to find the name. If a detail is not present, set its value to "Not specified".
                    2.  For "medication_details", first identify the names of the prescribed medications from the text. Then, for each medication name you identify, use your knowledge to generate a "description" and its "primary_use". The final output for this key should be a list of objects, where each object has "medication_name", "description", and "primary_use". If no medications are found, return an empty list.

                    Do not make up information that is not in the text for patient details. For medication details, rely on your own knowledge for description and use.
                    
                    Prescription Text:
                    {extracted_text}
                    """

                    response = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": "You are a helpful medical assistant that extracts prescription details into a structured JSON format."},
                            {"role": "user", "content": prompt}
                        ],
                        max_completion_tokens=800,
                        temperature=0.2, # Lower temperature for more factual extraction
                        model=deployment,
                        response_format={"type": "json_object"},
                    )
                    llm_output = response.choices[0].message.content.strip()

                try:
                    parsed = json.loads(llm_output)
                    st.success("✅ Analysis Complete!")

                    st.subheader("👤 Patient Details")
                    patient_details = parsed.get("patient_details", {})
                    if any(val != "Not specified" for val in patient_details.values()):
                        st.markdown(f"**Name:** {patient_details.get('name', 'Not specified')}")
                        st.markdown(f"**Age:** {patient_details.get('age', 'Not specified')}")
                        st.markdown(f"**Gender:** {patient_details.get('gender', 'Not specified')}")
                    else:
                        st.write("No patient details could be extracted from the prescription.")

                    st.subheader("💊 Medication Details")
                    med_details = parsed.get("medication_details", [])
                    if med_details:
                        for med in med_details:
                            st.markdown(f"**{med.get('medication_name', 'N/A')}**")
                            st.markdown(f"  - **Description:** {med.get('description', 'Not specified.')}")
                            st.markdown(f"  - **Primary Use:** {med.get('primary_use', 'Not specified.')}")
                            st.divider()
                    else:
                        st.write("No medication details could be extracted from the prescription.")

                except Exception as e:
                    st.error("⚠️ AI did not return valid JSON. Showing raw output:")
                    st.write(llm_output)
