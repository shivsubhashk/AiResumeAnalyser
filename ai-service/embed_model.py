from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union

class EmbeddingModel:
    def __init__(self):
        self.model_name = "sentence-transformers/all-mpnet-base-v2"
        self.model = SentenceTransformer(self.model_name)
    
    def get_embeddings(self, text: Union[str, List[str]]) -> dict:
        """
        Generate embeddings for text using MPNet model.
        
        Args:
            text (str or List[str]): Input text or list of texts to embed
            
        Returns:
            dict: Dictionary containing embeddings and metadata
        """
        try:
            # Convert single string to list for processing
            if isinstance(text, str):
                texts = [text]
            else:
                texts = text
            
            # Generate embeddings
            embeddings = self.model.encode(texts, convert_to_tensor=False)
            
            # Convert to list for JSON serialization
            embeddings_list = embeddings.tolist() if hasattr(embeddings, 'tolist') else embeddings
            
            return {
                'embeddings': embeddings_list,
                'dimension': len(embeddings_list[0]) if embeddings_list else 0,
                'num_texts': len(texts)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'embeddings': [],
                'dimension': 0,
                'num_texts': 0
            }
    
    def get_single_embedding(self, text: str) -> List[float]:
        """
        Get embedding for a single text string.
        
        Args:
            text (str): Input text to embed
            
        Returns:
            List[float]: Embedding vector
        """
        try:
            embedding = self.model.encode(text, convert_to_tensor=False)
            return embedding.tolist()
        except Exception as e:
            return []

# Global instance
embed_model = EmbeddingModel()

def get_embeddings(text: Union[str, List[str]]) -> dict:
    """Global function to get embeddings for text."""
    return embed_model.get_embeddings(text)

def get_single_embedding(text: str) -> List[float]:
    """Global function to get embedding for a single text string."""
    return embed_model.get_single_embedding(text) 