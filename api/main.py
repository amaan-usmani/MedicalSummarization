import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import fitz  # PyMuPDF
from docx import Document
import io
from werkzeug.utils import secure_filename

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

# Lazy-load heavy models to avoid slow startup
_summarizer = None
_ner = None


def get_summarizer():
    global _summarizer
    if _summarizer is None:
        from src.transformer_models.bart_model import BARTSummarizer
        _summarizer = BARTSummarizer()
    return _summarizer


def get_ner():
    global _ner
    if _ner is None:
        from src.ner.bert_ner import ClinicalNER
        _ner = ClinicalNER()
    return _ner


# ── Serve Frontend ──────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


# ── API Endpoints ───────────────────────────────────────────────────────────
@app.route("/api/summarize", methods=["POST"])
def summarize():
    """Generate an abstractive summary of medical text using BART."""
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400

    max_len = data.get("max_length", 150)
    min_len = data.get("min_length", 40)

    try:
        summary = get_summarizer().summarize(text, max_length=max_len, min_length=min_len)
        return jsonify({"summary": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/ner", methods=["POST"])
def ner():
    """Extract clinical named entities using biomedical BERT."""
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400

    threshold = data.get("confidence_threshold", 0.60)

    try:
        entities = get_ner().extract_entities(text, confidence_threshold=threshold)
        return jsonify({"entities": entities})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/pipeline", methods=["POST"])
def pipeline():
    """Full pipeline: summarization + NER on both original and summary."""
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "No text provided"}), 400

    try:
        from src.pipeline.inference import run_pipeline
        result = run_pipeline(text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/upload", methods=["POST"])
def upload_file():
    """Upload a medical report document (PDF, DOCX, TXT) and extract insights."""
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    
    text = ""
    try:
        if ext == '.pdf':
            pdf_bytes = file.read()
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            for page in doc:
                text += page.get_text()
            doc.close()
        elif ext == '.docx':
            docx_bytes = io.BytesIO(file.read())
            doc = Document(docx_bytes)
            text = "\n".join([para.text for para in doc.paragraphs])
        elif ext == '.txt':
            text = file.read().decode('utf-8')
        else:
            return jsonify({"error": "Unsupported file format. Please upload PDF, DOCX, or TXT."}), 400
            
        text = text.strip()
        if not text:
            return jsonify({"error": "No text extracted from the document."}), 400
            
        from src.pipeline.inference import run_pipeline
        result = run_pipeline(text)
        # Include original extracted text so frontend can display it
        result["original"] = text
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": f"Error processing file: {str(e)}"}), 500


@app.route("/api/samples", methods=["GET"])
def samples():
    """Return pre-loaded medical text samples for demonstration."""
    sample_texts = [
        {
            "title": "Acute Myocardial Infarction",
            "text": "Patient is a 45-year-old male presenting with severe chest pain and shortness of breath. He has a history of hypertension and Type 2 diabetes. ECG shows ST-segment elevation indicative of an acute myocardial infarction. Patient was administered aspirin and nitroglycerin. Plan is to transfer to the cath lab immediately for angiography."
        },
        {
            "title": "Pneumonia Diagnosis",
            "text": "A 62-year-old female presents with a 5-day history of productive cough with yellow-green sputum, fever of 39.2°C, and pleuritic chest pain on the right side. Chest X-ray reveals right lower lobe consolidation. White blood cell count is elevated at 15,200/μL. Blood cultures were drawn and empiric antibiotic therapy with ceftriaxone and azithromycin was initiated. The patient was admitted for observation and IV hydration."
        },
        {
            "title": "Chronic Kidney Disease",
            "text": "Patient is a 58-year-old male with a history of long-standing hypertension and Type 2 diabetes mellitus. Lab results show serum creatinine of 3.2 mg/dL and eGFR of 22 mL/min/1.73m², consistent with Stage 4 chronic kidney disease. Urinalysis shows proteinuria. Patient was started on ACE inhibitor therapy and referred to nephrology for evaluation of renal replacement therapy options including dialysis and transplant."
        },
        {
            "title": "Stroke Assessment",
            "text": "A 71-year-old right-handed male was brought to the emergency department with acute onset of left-sided weakness and slurred speech approximately 2 hours ago. CT head without contrast shows no hemorrhage. CT angiography reveals occlusion of the right middle cerebral artery. NIHSS score is 14. Patient is within the thrombolysis window and IV alteplase was administered. Neurology and interventional radiology consulted for possible thrombectomy."
        },
        {
            "title": "Post-Surgical Follow-up",
            "text": "Patient is a 34-year-old female presenting for follow-up 2 weeks after laparoscopic cholecystectomy for acute calculous cholecystitis. She reports mild residual pain at the umbilical port site but no fever, nausea, or vomiting. Surgical wounds are clean, dry, and intact with no signs of infection. Diet has been gradually advanced and is now tolerating regular meals. Pathology confirmed chronic cholecystitis with cholelithiasis. Patient advised to continue gradual return to normal activity."
        }
    ]
    return jsonify({"samples": sample_texts})


@app.route("/api/architecture", methods=["GET"])
def architecture():
    """Return project architecture information for visualization."""
    arch = {
        "pipeline": {
            "name": "End-to-End Medical NLP Pipeline",
            "steps": [
                {"id": "input", "name": "Raw Medical Text", "icon": "📄", "desc": "Clinical notes, discharge summaries, radiology reports"},
                {"id": "preprocess", "name": "Preprocessing", "icon": "🔧", "desc": "Text cleaning, normalization, tokenization"},
                {"id": "summarize", "name": "BART Summarization", "icon": "📝", "desc": "facebook/bart-large-cnn with beam search (num_beams=4)"},
                {"id": "ner", "name": "Biomedical NER", "icon": "🏷️", "desc": "d4data/biomedical-ner-all with 30+ entity types"},
                {"id": "merge", "name": "Entity Merging", "icon": "🔀", "desc": "Union of entities from original text and summary"},
                {"id": "output", "name": "Structured Output", "icon": "📊", "desc": "Summary + categorized medical entities"}
            ]
        },
        "models": [
            {
                "name": "BART Summarizer",
                "type": "Transformer (Encoder-Decoder)",
                "base": "facebook/bart-large-cnn",
                "task": "Abstractive Text Summarization",
                "params": "406M parameters",
                "features": ["Beam search decoding", "Length penalty tuning", "N-gram repetition blocking"]
            },
            {
                "name": "Clinical NER",
                "type": "BERT Token Classification",
                "base": "d4data/biomedical-ner-all",
                "task": "Named Entity Recognition",
                "params": "110M parameters",
                "features": ["30+ biomedical entity types", "Confidence thresholding", "Label normalization"]
            },
            {
                "name": "LSTM Seq2Seq",
                "type": "RNN (Encoder-Decoder)",
                "base": "Custom Architecture",
                "task": "Sequence-to-Sequence Summarization",
                "params": "Configurable",
                "features": ["Bahdanau attention", "Teacher forcing", "Multi-layer LSTM"]
            }
        ],
        "entity_types": [
            "DISEASE", "SYMPTOM", "DRUG", "PROCEDURE", "ANATOMY",
            "LAB_VALUE", "DOSAGE", "SEVERITY", "AGE", "SEX",
            "DATE", "DURATION", "FREQUENCY", "HISTORY", "OUTCOME"
        ],
        "evaluation": {
            "metrics": ["ROUGE-1", "ROUGE-2", "ROUGE-L"],
            "description": "Measures overlap between generated and reference summaries using precision, recall, and F1-score."
        }
    }
    return jsonify(arch)


if __name__ == "__main__":
    print("\n[+] Medical Report Summarization -- Starting server...")
    print("    Frontend: http://localhost:5000")
    print("    API docs: http://localhost:5000/api/samples\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
