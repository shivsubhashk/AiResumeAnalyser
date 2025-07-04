from transformers import AutoTokenizer, AutoModelForTokenClassification
from transformers import pipeline
import torch

class NERModel:
    def __init__(self):
        self.model_name = "dslim/bert-base-NER"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForTokenClassification.from_pretrained(self.model_name)
        self.ner_pipeline = pipeline("ner", model=self.model, tokenizer=self.tokenizer)
    
    def extract_entities(self, text: str) -> dict:
        """
        Extract named entities from text using BERT NER model.
        
        Args:
            text (str): Input text to extract entities from
            
        Returns:
            dict: Dictionary containing extracted entities grouped by type
        """
        try:
            # Run NER pipeline
            entities = self.ner_pipeline(text)
            
            # Group entities by type
            grouped_entities = {}
            for entity in entities:
                entity_type = entity['entity']
                entity_text = entity['word']
                confidence = entity['score']
                
                if entity_type not in grouped_entities:
                    grouped_entities[entity_type] = []
                
                # Avoid duplicates and clean up text
                if entity_text not in [e['text'] for e in grouped_entities[entity_type]]:
                    grouped_entities[entity_type].append({
                        'text': entity_text,
                        'confidence': confidence
                    })
            
            return {
                'entities': grouped_entities,
                'total_entities': len(entities)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'entities': {},
                'total_entities': 0
            }

# Global instance
ner_model = NERModel()

def extract_entities(text: str) -> dict:
    """Global function to extract entities from text."""
    return ner_model.extract_entities(text) 