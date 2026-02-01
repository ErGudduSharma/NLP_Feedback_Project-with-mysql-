import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

nltk.download('stopwords')
nltk.download('wordnet')

class TextPreprocessor:
    def __init__(self):
        self.stopwords = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()

    def clean_text(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r'[^a-z ]', '', text)

        words = text.split()
        words = [w for w in words if w not in self.stopwords]
        words = [self.lemmatizer.lemmatize(w) for w in words]

        return ' '.join(words)
