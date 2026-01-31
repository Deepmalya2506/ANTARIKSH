from torch.utils.data import Dataset 
from typing import List, Optional
from pathlib import Path
from PIL import Image
from backend.utils.logger import logger
import torch
from torchvision.models import vit_b_16
import torch.nn as nn
from torchvision import transforms
import numpy as np
import os


class LoadData(Dataset):
    def __init__(self, image_path: List[str], transform=None):
        self.image_paths = image_path
        self.transform = transform

    def __len__(self) -> int:
        return len(self.image_paths)
    
    def __getitem__(self, index):
        img_path = self.image_paths[index]
        image = Image.open(img_path).convert("RGB") 
        try:
            if self.transform:
                image = self.transform(image)
            return image, str(img_path)
        except Exception as e:
            logger.error(f"Image load failed due to {e} | Path: {img_path}")
            raise


class FeatureExtractor:
    def __init__(self, device: Optional[str] = None) -> None:
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")

        # Load model without triggering auto-download
        self.model = vit_b_16(weights=None)

        # Load pre-downloaded weights from container path
        weights_path = "/root/.cache/torch/hub/checkpoints/vit_b_16-c867db91.pth"
        state_dict = torch.load(weights_path, map_location=self.device)
        self.model.load_state_dict(state_dict)

        # Remove classification head, keep feature extractor
        self.model.heads = nn.Sequential(nn.Identity())
        self.model.eval()

        self.feature_dim = 768

        self.transform = transforms.Compose([
            transforms.Resize(224),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        logger.info("ViT feature extractor initialized")
    
    @torch.no_grad()
    def extract_single_feature(self, image_path: str):
        try:
            image = Image.open(image_path).convert("RGB")
            image = self.transform(image).unsqueeze(0).to(self.device) # type: ignore
            features = self.model(image).cpu().numpy()

            norm = np.linalg.norm(features, axis=1, keepdims=True)
            features = np.divide(features, norm, out=np.zeros_like(features), where=norm != 0)

            return features.astype("float32")[0]
        except Exception as e:
            logger.error(f"Failed to process query image {image_path}: {e}")
            raise

    @torch.no_grad()
    def extract_batch_features(self, dataloader):
        all_embeddings = []
        all_paths = []
        logger.info("Feature extraction from the Images initiated...")
        for images, paths in dataloader:
            images = images.to(self.device)
            features = self.model(images).cpu().numpy()

            norm = np.linalg.norm(features, axis=1, keepdims=True)
            features = np.divide(features, norm, where=norm != 0)

            all_embeddings.append(features.astype('float32'))
            all_paths.extend(paths)

        logger.info("Feature extraction from the Images is successful !")
        return np.vstack(all_embeddings), all_paths
