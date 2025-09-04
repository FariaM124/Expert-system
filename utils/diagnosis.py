# Diagnosis logic
import csv
from collections import defaultdict

def load_dataset(file_path):
    """Load the disease dataset from a CSV file."""
    diseases = {}
    try:
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                disease = row["Disease"].strip().lower()
                symptoms = [s.strip().lower() for s in row["Symptoms"].split(',')]
                treatment = row["Treatment"].strip()
                medicines = row.get("Medicines", "").strip()
                
                diseases[disease] = {
                    "symptoms": symptoms,
                    "treatment": treatment,
                    "medicines": medicines
                }
    except Exception as e:
        print(f"Error loading dataset: {e}")
    return diseases

def get_all_symptoms(diseases):
    """Extract all unique symptoms from the disease dataset."""
    all_symptoms = set()
    for disease_info in diseases.values():
        all_symptoms.update(disease_info["symptoms"])
    return sorted(list(all_symptoms))

def calculate_confidence(matched_symptoms, total_symptoms):
    """Calculate confidence percentage based on matched symptoms."""
    if total_symptoms == 0:
        return 0
    return round((matched_symptoms / total_symptoms) * 100, 2)

def diagnose_by_symptom(diseases, input_symptoms):
    """
    Diagnose diseases based on input symptoms using forward chaining.
    Returns a list of potential diseases with confidence scores.
    """
    if not input_symptoms:
        return []
    
    # Convert input symptoms to lowercase for matching
    input_symptoms = [symptom.lower() for symptom in input_symptoms]
    
    disease_scores = {}
    for disease, info in diseases.items():
        matched = sum(1 for symptom in input_symptoms if symptom in info["symptoms"])
        if matched > 0:
            # Calculate both match against disease symptoms and comprehensiveness
            confidence = calculate_confidence(matched, len(info["symptoms"]))
            symptom_coverage = calculate_confidence(matched, len(input_symptoms))
            
            # Weighted score - disease match is more important than coverage
            weighted_confidence = (confidence * 0.7) + (symptom_coverage * 0.3)
            
            disease_scores[disease] = {
                "matched_symptoms": matched,
                "total_disease_symptoms": len(info["symptoms"]),
                "confidence": confidence,
                "symptom_coverage": symptom_coverage,
                "weighted_confidence": weighted_confidence,
                "treatment": info["treatment"],
                "medicines": info.get("medicines", "")
            }
    
    # Sort by weighted confidence score
    results = sorted(
        [{"disease": disease, **info} for disease, info in disease_scores.items()],
        key=lambda x: x["weighted_confidence"],
        reverse=True
    )
    
    return results

def diagnose_by_disease(diseases, disease_name, user_responses):
    """
    Validate if the user has a specific disease based on responses (backward chaining).
    Returns diagnosis result with confidence.
    """
    if disease_name not in diseases:
        return None
    
    disease_info = diseases[disease_name]
    symptoms = disease_info["symptoms"]
    
    matched_symptoms = sum(1 for symptom in symptoms if user_responses.get(symptom, False))
    
    confidence = calculate_confidence(matched_symptoms, len(symptoms))
    
    result = {
        "disease": disease_name,
        "matched_symptoms": matched_symptoms,
        "total_symptoms": len(symptoms),
        "confidence": confidence,
        "treatment": disease_info["treatment"],
        "medicines": disease_info.get("medicines", "")
    }
    
    return result