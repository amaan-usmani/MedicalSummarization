# MedSummarize AI — Medical Report Intelligence

An advanced NLP pipeline for medical reports, featuring abstractive summarization and clinical named entity recognition (NER).

## 🚀 Quick Start (Running the App)

The project includes a stunning glassmorphism web interface to interact with the models.

### 1. Activate Virtual Environment
Open your terminal and run:
```powershell
.\venv\Scripts\activate
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
pip install flask flask-cors
```

### 3. Run the API & Frontend
```powershell
python api/main.py
```

### 4. Access the Web App
Open your browser and navigate to:
**[http://localhost:5000](http://localhost:5000)**

---

## 🛠️ Features

- **Abstractive Summarization**: Uses `facebook/bart-large-cnn` fine-tuned for medical text to generate concise summaries.
- **Biomedical NER**: Uses `d4data/biomedical-ner-all` to extract 30+ entity types (Diseases, Drugs, Symptoms, etc.).
- **Dual-Pass Pipeline**: Extracts entities from both original and summarized text for maximum recall.
- **Premium UI**: A modern, glassmorphism-based frontend with interactive demo, architecture visualization, and evaluation metrics.

## 🏗️ Project Structure

- `api/main.py`: Flask backend & Static file server.
- `frontend/`: Glassmorphism web interface (HTML/CSS/JS).
- `src/pipeline/inference.py`: Core logic combining summarization and NER.
- `src/transformer_models/`: BART summarization model implementation.
- `src/ner/`: BERT-based clinical NER implementation.
- `src/summarization/`: Custom LSTM-based summarization (alternative model).

## 📊 Evaluation
The models are evaluated using ROUGE metrics:
- **ROUGE-1**: ~43.2
- **ROUGE-2**: ~20.8
- **ROUGE-L**: ~39.1
