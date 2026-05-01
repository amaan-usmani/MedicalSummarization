import pandas as pd
from transformers import BartTokenizer, BartForConditionalGeneration, Trainer, TrainingArguments

DATA_PATH = "data/processed/data.csv"

def train():
    df = pd.read_csv(DATA_PATH)

    tokenizer = BartTokenizer.from_pretrained("facebook/bart-large-cnn")
    model = BartForConditionalGeneration.from_pretrained("facebook/bart-large-cnn")

    inputs = tokenizer(
        df["article"].tolist(),
        max_length=512,
        truncation=True,
        padding=True,
        return_tensors="pt"
    )

    labels = tokenizer(
        df["summary"].tolist(),
        max_length=128,
        truncation=True,
        padding=True,
        return_tensors="pt"
    )

    inputs["labels"] = labels["input_ids"]

    training_args = TrainingArguments(
        output_dir="./results",
        per_device_train_batch_size=2,
        num_train_epochs=1
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=inputs
    )

    trainer.train()

if __name__ == "__main__":
    train()