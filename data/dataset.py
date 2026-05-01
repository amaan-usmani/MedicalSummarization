from datasets import load_dataset

def load_cnn_data():
    dataset = load_dataset("ccdv/cnn_dailymail", "3.0.0")
    return dataset