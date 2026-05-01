from src.transformer_models.bart_model import BARTSummarizer
from src.ner.bert_ner import ClinicalNER
from src.pipeline.clinical_insights import generate_clinical_insights
import re

summarizer = BARTSummarizer()
ner = ClinicalNER()

def compute_attention_map(text, summary, detailed_entities):
    summary_lower = summary.lower()
    summary_words = set(re.findall(r'\w+', summary_lower))
    stopwords = {"is", "a", "the", "and", "or", "of", "to", "in", "with", "for", "on", "was", "were", "are", "at", "an", "has", "had", "he", "she", "it", "they", "this", "that", "patient"}
    summary_words = {w for w in summary_words if w not in stopwords and len(w) > 2}
    
    tokens = []
    for match in re.finditer(r'\S+|\s+', text):
        token_text = match.group()
        start, end = match.span()
        
        if token_text.isspace():
            tokens.append({"text": token_text, "weight": 0.0})
            continue
            
        weight = 0.0
        is_entity = False
        for ent in detailed_entities:
            if ent.get("start") is not None and ent.get("end") is not None:
                if max(start, ent["start"]) < min(end, ent["end"]):
                    weight = max(weight, ent["score"])
                    is_entity = True
                    
        if not is_entity:
            word_clean = re.sub(r'[^\w]', '', token_text.lower())
            if word_clean in summary_words:
                weight = 0.45
            else:
                weight = 0.05
                
        tokens.append({"text": token_text, "weight": weight})
        
    return tokens

def run_pipeline(text):
    """End-to-end pipeline: raw medical text → summary → medical entities."""
    summary = summarizer.summarize(text)

    # Extract entities from the *original* text for maximum recall,
    # then also from the summary so both are available.
    entities_from_original = ner.extract_entities(text)
    entities_from_summary = ner.extract_entities(summary)

    # Merge: union of entities found in both passes
    merged_entities = {}
    all_labels = set(entities_from_original) | set(entities_from_summary)
    for label in sorted(all_labels):
        merged = set(entities_from_original.get(label, []))
        merged |= set(entities_from_summary.get(label, []))
        merged_entities[label] = sorted(merged)

    detailed_entities = ner.extract_detailed_entities(text)
    attention_map = compute_attention_map(text, summary, detailed_entities)

    insights = generate_clinical_insights(text, merged_entities)

    return {
        "original": text,
        "summary": summary,
        "entities": merged_entities,
        "insights": insights,
        "attention_map": attention_map
    }