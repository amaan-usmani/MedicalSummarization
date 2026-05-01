import re
import pandas as pd
from datasets import load_dataset
import os

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9 ]", "", text)
    return text

def preprocess_and_save(save_path="data/processed/data.csv", limit=1000):
    dataset = load_dataset("cnn_dailymail", "3.0.0", split=f"train[:{limit}]")

    articles = [clean_text(x["article"]) for x in dataset]
    summaries = [clean_text(x["highlights"]) for x in dataset]

    df = pd.DataFrame({
        "article": articles,
        "summary": summaries
    })

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    df.to_csv(save_path, index=False)

    print(f"✅ Saved preprocessed data to {save_path}")

if __name__ == "__main__":
    preprocess_and_save()