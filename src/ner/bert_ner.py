from transformers import AutoTokenizer, AutoModelForTokenClassification
from transformers import pipeline
from collections import defaultdict


class ClinicalNER:
    """Biomedical Named Entity Recognition using d4data/biomedical-ner-all.

    This model is trained on multiple biomedical/clinical NER corpora and
    recognises entity types relevant to medical text:
        Detailed_description, Sign_symptom, Diagnostic_procedure,
        Medication, Biological_structure, Disease_disorder, etc.

    We map these fine-grained labels to cleaner, coarser groups so the
    output is immediately useful downstream.
    """

    # Mapping from the model's fine-grained labels → user-friendly groups.
    LABEL_MAP = {
        "Disease_disorder":     "DISEASE",
        "Sign_symptom":         "SYMPTOM",
        "Medication":           "DRUG",
        "Diagnostic_procedure": "PROCEDURE",
        "Biological_structure": "ANATOMY",
        "Clinical_event":      "EVENT",
        "Lab_value":            "LAB_VALUE",
        "Therapeutic_procedure":"PROCEDURE",
        "Detailed_description": "DESCRIPTION",
        "Activity":             "ACTIVITY",
        "Age":                  "AGE",
        "Date":                 "DATE",
        "Duration":             "DURATION",
        "Frequency":            "FREQUENCY",
        "History":              "HISTORY",
        "Severity":             "SEVERITY",
        "Sex":                  "SEX",
        "Shape":                "SHAPE",
        "Area":                 "AREA",
        "Color":                "COLOR",
        "Dosage":               "DOSAGE",
        "Administration":       "ADMINISTRATION",
        "Family_history":       "FAMILY_HISTORY",
        "Outcome":              "OUTCOME",
        "Subject":              "SUBJECT",
        "Coreference":          "COREFERENCE",
        "Nonbiological_location": "LOCATION",
        "Occupation":           "OCCUPATION",
        "Other_entity":         "OTHER",
        "Other_event":          "OTHER",
    }

    def __init__(self, model_name="d4data/biomedical-ner-all"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForTokenClassification.from_pretrained(model_name)

        self.ner_pipeline = pipeline(
            "ner",
            model=self.model,
            tokenizer=self.tokenizer,
            aggregation_strategy="simple"
        )

    def _normalise_label(self, raw_label: str) -> str:
        """Map the model's entity_group label to a cleaner category."""
        return self.LABEL_MAP.get(raw_label, raw_label.upper())

    def extract_entities(self, text, confidence_threshold=0.60):
        """Run NER on *text* and return entities grouped by type."""
        raw_entities = self.ner_pipeline(text)

        grouped = defaultdict(set)
        for ent in raw_entities:
            if ent["score"] < confidence_threshold:
                continue

            label = self._normalise_label(ent["entity_group"])
            word = ent["word"].strip()
            if word:  # skip empty tokens
                grouped[label].add(word)

        # Convert sets → sorted lists for deterministic output
        return {label: sorted(words) for label, words in grouped.items()}

    def extract_detailed_entities(self, text, confidence_threshold=0.60):
        """Return a list of entities with character offsets and scores."""
        raw_entities = self.ner_pipeline(text)
        detailed = []
        for ent in raw_entities:
            if ent["score"] < confidence_threshold:
                continue
            label = self._normalise_label(ent["entity_group"])
            word = ent["word"].strip()
            if word:
                detailed.append({
                    "label": label,
                    "word": word,
                    "start": ent.get("start"),
                    "end": ent.get("end"),
                    "score": float(ent["score"])
                })
        return detailed