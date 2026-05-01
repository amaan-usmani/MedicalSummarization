def generate_clinical_insights(text, entities):
    """
    Generate structured clinical insights from medical text and extracted entities.
    Returns Risk Level, Diseases, Medications, and Recommended Actions.
    """
    text_lower = text.lower()
    
    # 1. Risk Level Assessment (Rule-based heuristics)
    high_risk_keywords = ['immediate', 'severe', 'acute', 'infarction', 'stroke', 'emergency', 'stat', 'hemorrhage', 'critical']
    medium_risk_keywords = ['chronic', 'observation', 'moderate', 'stable', 'admitted', 'mild']
    
    risk_level = "LOW"
    if any(kw in text_lower for kw in high_risk_keywords):
        risk_level = "HIGH"
    elif any(kw in text_lower for kw in medium_risk_keywords):
        risk_level = "MEDIUM"
        
    # 2. Recommended Action Generation
    recommended_actions = []
    if "cath lab" in text_lower or "angiography" in text_lower or "myocardial infarction" in text_lower:
        recommended_actions.append("Immediate cardiac intervention required.")
    if "stroke" in text_lower or "alteplase" in text_lower or "occlusion" in text_lower:
        recommended_actions.append("Neurology consultation and possible thrombectomy.")
    if "pneumonia" in text_lower or "consolidation" in text_lower:
        recommended_actions.append("Antibiotic therapy and respiratory monitoring.")
    if "kidney disease" in text_lower or "egfr" in text_lower:
        recommended_actions.append("Nephrology referral for renal function management.")
    
    if not recommended_actions:
        if risk_level == "HIGH":
            recommended_actions.append("Urgent clinical evaluation required.")
        elif risk_level == "MEDIUM":
            recommended_actions.append("Schedule follow-up appointment.")
        else:
            recommended_actions.append("Routine monitoring as needed.")
            
    # 3. Diseases & Medications
    diseases = entities.get('DISEASE', [])
    medications = entities.get('DRUG', [])
    
    return {
        "risk_level": risk_level,
        "diseases": diseases,
        "medications": medications,
        "recommended_action": recommended_actions
    }
