from torch.utils.data import Dataset 
from typing import List, Optional
from pathlib import Path
from PIL import Image
from backend.utils.logger import logger
import torch
from torchvision.models import vit_b_16, ViT_B_16_Weights
import torch.nn as nn
from torchvision import transforms
import numpy as np
import os



class LoadData(Dataset):
    def __init__(self, image_path: List[str], transform=None):
        self.image_paths=image_path
        self.transform=transform

    def __len__(self) -> int:
        return len(self.image_paths)
    
    def __getitem__(self, index):
        
        img_path=self.image_paths[index]
        # some images might be grayscale while the model expects color, so convert to RGB
        image=Image.open(img_path).convert("RGB") 
        try:
            if self.transform:
                image=self.transform(image)
            return image, str(img_path)
        except Exception as e:
            logger.error(f"Image load failed due to {e} | Path: {img_path}")
            raise

class FeatureExtractor:
    def __init__(self, device: Optional[str]=None) -> None:
        self.device =device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Using device: {self.device}")
    

        weights=ViT_B_16_Weights.IMAGENET1K_V1
        self.model=vit_b_16(weights=weights)

        # the VisionTransformer ususlly classies images after extracting features and storingt them as arrays
        # But here we only want the extrated features and not the classifications, so we need to remove the last layer

        self.model.heads=nn.Sequential(nn.Identity())

        self.model.eval()

        self.feature_dim=768

        self.transform=transforms.Compose([
            transforms.Resize(224),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
                )
            ]
        )

        logger.info("ViT feature extractor initialized")
    
    @torch.no_grad()
    def extract_single_feature(self, image_path: str):
        """Extract embedding from a single query image."""
        try:
            image = Image.open(image_path).convert("RGB")
            image = self.transform(image).unsqueeze(0).to(self.device)  # works perfect in runtime # type: ignore
            # typecheck error where the image is considered as an 'image' instead of a tensor...

            features = self.model(image).cpu().numpy()

            # L2 normalization
            norm = np.linalg.norm(features, axis=1, keepdims=True)
            features = np.divide(features, norm, out=np.zeros_like(features), where=norm!=0)

            return features.astype("float32")[0]  # return single vector
        except Exception as e:
            logger.error(f"Failed to process query image {image_path}: {e}")
            raise



    @torch.no_grad()
    def extract_batch_features(self, dataloader):

        all_embeddings=[]
        all_paths=[]
        logger.info("Feature extraction from the Images initiated...")
        for images, paths in dataloader:
            images=images.to(self.device)
            features=self.model(images).cpu().numpy() # this is now an array of embeddings for every batch 

            # Embeddings should be unit vector, this makes similarity search easier

            norm=np.linalg.norm(features, axis=1, keepdims=True)
            features = np.divide(features, norm, where=norm!=0)
             # divides each vector by its norm to get unit len

            all_embeddings.append(features.astype('float32')) # float32 is efficient for indexing
            all_paths.extend(paths)

        logger.info("Feature extraction from the Images is successful !")
        return np.vstack(all_embeddings),all_paths # stacks all batch arrays vertically 
# the all_embeddings is now a Embeddings matrix where each row is a normalized feature vector for one image. 

