from torch.utils.data import DataLoader
from src.data.dataset import SummarizationDataset

def get_dataloader(file_path, batch_size=8):
    dataset = SummarizationDataset(file_path)
    
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True
    )