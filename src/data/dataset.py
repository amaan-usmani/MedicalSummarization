import pandas as pd

class SummarizationDataset:
    def __init__(self, file_path):
        self.df = pd.read_csv(file_path)

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        return {
            "article": self.df.iloc[idx]["article"],
            "summary": self.df.iloc[idx]["summary"]
        }