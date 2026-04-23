import re
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class MalayTextCleaner:
    def __init__(self):
        """Load all Malay resources"""
        self.data_dir = Path(__file__).parent.parent.parent / 'data'
        
        # Load typo mapping
        self.typo_mapping = self.load_json('typo_mapping.json')
        
        # Load stop words
        self.stop_words = self.load_stopwords()
        
        # Load Malay emoji mapping
        self.emoji_mapping = self.load_json('emoji_mapping.json')
        
        logger.info(f"Loaded {len(self.typo_mapping)} typo mappings")
        logger.info(f"Loaded {len(self.stop_words)} stop words")
        logger.info(f"Loaded {len(self.emoji_mapping)} Malay emoji mappings")
    
    def load_json(self, filename):
        """Load JSON file safely"""
        file_path = self.data_dir / filename
        
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            logger.warning(f"File not found: {file_path}")
            return {}
    
    def load_stopwords(self):
        """Load Malay stop words"""
        file_path = self.data_dir / 'stopwords_malay.txt'
        
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return set(word.strip().lower() for word in f.readlines())
        else:
            # Default Malay stop words
            return {
                'yang', 'dan', 'di', 'ke', 'dari', 'ini', 'itu', 'untuk',
                'dengan', 'pada', 'adalah', 'ia', 'mereka', 'kita', 'kami',
                'anda', 'saya', 'aku', 'kamu', 'dia'
            }
    
    def convert_emojis_to_malay(self, text):
        """Convert emojis to Malay words"""
        for emoji, malay_word in self.emoji_mapping.items():
            if emoji in text:
                text = text.replace(emoji, f" {malay_word} ")
                logger.debug(f"Converted emoji {emoji} -> {malay_word}")
        
        return text
    
    def fix_typos(self, text):
        """Fix common Malay typos"""
        words = text.split()
        corrected_words = []
        
        for word in words:
            if word.lower() in self.typo_mapping:
                corrected_words.append(self.typo_mapping[word.lower()])
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)
    
    def remove_stopwords(self, text):
        """Remove Malay stop words"""
        words = text.split()
        filtered_words = [word for word in words if word.lower() not in self.stop_words]
        return ' '.join(filtered_words)
    
    def clean_whatsapp_text(self, text):
        """
        Complete text cleaning for Malay sentiment analysis
        """
        if not text:
            return ""
        
        original_text = text
        logger.debug(f"Original: {original_text[:100]}...")
        
        # 1. Convert emojis to Malay words (BEFORE removing punctuation)
        text = self.convert_emojis_to_malay(text)
        
        # 2. Convert to lowercase
        text = text.lower()
        
        # 3. Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text)
        
        # 4. Remove mentions
        text = re.sub(r'@\w+', '', text)
        
        # 5. Remove punctuation (keep letters, numbers, spaces)
        text = re.sub(r'[^\w\s]', '', text)
        
        # 6. Remove extra whitespace
        text = ' '.join(text.split())
        
        # 7. Fix typos
        text = self.fix_typos(text)
        
        # 8. Remove stop words
        text = self.remove_stopwords(text)
        
        logger.debug(f"Cleaned: {text[:100]}...")
        
        return text
    
    def batch_clean_conversations(self):
        """Clean all conversations without cleaned_text"""
        from ..models import Conversation
        
        conversations = Conversation.objects.filter(cleaned_text__isnull=True)
        count = 0
        
        for conv in conversations:
            conv.cleaned_text = self.clean_whatsapp_text(conv.message)
            conv.save()
            count += 1
        
        logger.info(f"Cleaned {count} conversations")
        return count

# Create singleton instance
cleaner = MalayTextCleaner()

# Convenience functions
def clean_whatsapp_text(text):
    return cleaner.clean_whatsapp_text(text)

def batch_clean_conversations():
    return cleaner.batch_clean_conversations()

def test_cleaner():

    test_messages = [
        "Terima kasih! 👍",
        "Saya gembira 😊",
        "Saya sedih 😢",
        "terimekasih cikgu",
        "sgt bagus!",
    ]

    print("\n" + "="*50)
    print("TESTING TEXT CLEANER")
    print("="*50)
    
    for msg in test_messages:
        cleaned = clean_whatsapp_text(msg)
        print(f"\nOriginal: {msg}")
        print(f"Cleaned:  {cleaned}")
        print("-"*30)
    
    print("\n✅ Test complete!")

if __name__ == "__main__":
    test_cleaner()