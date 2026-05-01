import re
import pandas as pd
import os

def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9 ]", "", text)
    return text

def preprocess(dataset, save_path="data/processed/data.csv"):
    articles = [clean_text(x["article"]) for x in dataset]
    summaries = [clean_text(x["highlights"]) for x in dataset]

    df = pd.DataFrame({
        "article": articles,
        "summary": summaries
    })

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    df.to_csv(save_path, index=False)

    print(f"✅ Data saved at: {save_path}")

    return df