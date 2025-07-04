from transformers import AutoTokenizer, AutoModelForTokenClassification
from transformers import pipeline
import torch

class KeyphraseModel:
    def __init__(self):
        self.model_name = "ml6team/keyphrase-extraction-distilbert-inspec"
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForTokenClassification.from_pretrained(self.model_name)
        self.keyphrase_pipeline = pipeline("token-classification", model=self.model, tokenizer=self.tokenizer)
    
    def extract_keyphrases(self, text: str) -> dict:
        """
        Extract keyphrases from text using DistilBERT keyphrase extraction model.
        
        Args:
            text (str): Input text to extract keyphrases from
            
        Returns:
            dict: Dictionary containing extracted keyphrases with confidence scores
        """
        try:
            # Run keyphrase extraction pipeline
            keyphrases = self.keyphrase_pipeline(text)
            
            # Process and clean keyphrases
            extracted_keyphrases = []
            current_keyphrase = ""
            current_confidence = 0.0
            keyphrase_count = 0
            
            for item in keyphrases:
                if item['entity'] == 'B-KP':  # Beginning of keyphrase
                    # Save previous keyphrase if exists
                    if current_keyphrase:
                        extracted_keyphrases.append({
                            'keyphrase': current_keyphrase.strip(),
                            'confidence': current_confidence / keyphrase_count if keyphrase_count > 0 else 0.0
                        })
                    
                    # Start new keyphrase
                    current_keyphrase = item['word']
                    current_confidence = item['score']
                    keyphrase_count = 1
                    
                elif item['entity'] == 'I-KP':  # Inside keyphrase
                    current_keyphrase += " " + item['word']
                    current_confidence += item['score']
                    keyphrase_count += 1
            
            # Add the last keyphrase
            if current_keyphrase:
                extracted_keyphrases.append({
                    'keyphrase': current_keyphrase.strip(),
                    'confidence': current_confidence / keyphrase_count if keyphrase_count > 0 else 0.0
                })
            
            # Sort by confidence and remove duplicates
            unique_keyphrases = []
            seen_keyphrases = set()
            
            for kp in sorted(extracted_keyphrases, key=lambda x: x['confidence'], reverse=True):
                if kp['keyphrase'].lower() not in seen_keyphrases:
                    unique_keyphrases.append(kp)
                    seen_keyphrases.add(kp['keyphrase'].lower())
            
            return {
                'keyphrases': unique_keyphrases,
                'total_keyphrases': len(unique_keyphrases)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'keyphrases': [],
                'total_keyphrases': 0
            }

# Global instance
keyphrase_model = KeyphraseModel()

def extract_keyphrases(text: str) -> dict:
    """Global function to extract keyphrases from text."""
    return keyphrase_model.extract_keyphrases(text) 