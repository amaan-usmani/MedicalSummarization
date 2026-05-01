import sys
import os

# Add the project root to the path so it can find the 'src' module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pipeline.inference import run_pipeline

def main():
    sample_medical_text = """
    Patient is a 45-year-old male presenting with severe chest pain and shortness of breath. 
    He has a history of hypertension and Type 2 diabetes. ECG shows ST-segment elevation 
    indicative of an acute myocardial infarction. Patient was administered aspirin and 
    nitroglycerin. Plan is to transfer to the cath lab immediately for angiography.
    """
    
    print("Running medical report summarization and entity extraction...\n")
    result = run_pipeline(sample_medical_text)
    
    print("--- ORIGINAL TEXT ---")
    print(result["original"].strip())
    
    print("\n--- SUMMARY ---")
    print(result["summary"])
    
    print("\n--- ENTITIES ---")
    entities = result["entities"]
    if entities:
        for label, words in entities.items():
            print(f"  {label}: {', '.join(words)}")
    else:
        print("  No entities found.")

if __name__ == "__main__":
    main()
