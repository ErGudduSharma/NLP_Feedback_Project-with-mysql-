import pickle

class FeatureExtractor:
    def __init__(self):
        self.vectorizer = pickle.load(open("models/tfidf_vectorizer.pkl", "rb"))

    def transform(self, text):
        return self.vectorizer.transform(text)
