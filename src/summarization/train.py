from src.data.dataloader import get_dataloader

DATA_PATH = "data/processed/data.csv"

def train():
    dataloader = get_dataloader(DATA_PATH)

    for batch in dataloader:
        articles = batch["article"]
        summaries = batch["summary"]

        # TODO: Tokenization + model forward pass
        print(articles[0])  # debug

if __name__ == "__main__":
    train()