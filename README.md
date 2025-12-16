# Medical Report Summarization & Disease Detection

A Streamlit-based web application that uses Azure OpenAI to analyze and summarize medical reports, and extract information from prescriptions using OCR technology.

## Features

- **Medical Report Summarizer**: Upload PDF medical reports and get AI-powered summaries with key predictions
- **Prescription Analyzer**: Extract patient details and medication information from prescription images/PDFs using OCR

## Prerequisites

- Python 3.9 or higher
- Tesseract OCR installed on your system
  - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki) and install
  - **macOS**: `brew install tesseract`
  - **Linux**: `sudo apt-get install tesseract-ocr`
- Azure OpenAI account with API credentials

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Nithin11S/Medical-disease-detection.git
   cd Medical-disease-detection
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - **Windows**:
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**
   
   Create a `.env` file in the root directory with your Azure OpenAI credentials:
   ```env
   AZURE_OPENAI_ENDPOINT=your_endpoint_here
   AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment_name
   AZURE_OPENAI_API_KEY=your_api_key_here
   AZURE_OPENAI_API_VERSION=2024-02-15-preview
   ```

6. **Configure Tesseract path (if needed)**
   
   If Tesseract is not in your system PATH, update the path in `app.py` (line 14):
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

## Usage

1. **Start the Streamlit application**
   ```bash
   streamlit run app.py
   ```

2. **Open your browser**
   
   The application will automatically open at `http://localhost:8501`

3. **Use the application**
   - Select "Medical Report Summarizer" to analyze PDF medical reports
   - Select "Prescription Analyzer" to extract information from prescription images/PDFs
   - Upload your files and click the analyze button

## Project Structure

```
Medical-disease-detection/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (not tracked in git)
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Technologies Used

- **Streamlit**: Web application framework
- **Azure OpenAI**: AI-powered text analysis
- **PyMuPDF (fitz)**: PDF processing
- **Pytesseract**: OCR for text extraction from images
- **Pillow (PIL)**: Image processing
- **python-dotenv**: Environment variable management

## Important Notes

- This application is for educational/demonstration purposes
- Always ensure patient data privacy and comply with HIPAA regulations in production
- The AI-generated summaries should not replace professional medical advice
- Keep your `.env` file secure and never commit it to version control

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Author

Nithin S

## Support

For issues and questions, please open an issue on the GitHub repository.

