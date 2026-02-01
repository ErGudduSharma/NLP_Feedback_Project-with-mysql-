import sys
import os

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)


import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

from app.services.text_preprocessing import TextPreprocessor


# Load data from MySQL
from app.database import engine
from sqlalchemy import text

query = "SELECT feedback_text, label FROM raw_feedback WHERE label IS NOT NULL"
data = pd.read_sql(query, engine)

if data.empty:
    print("Error: No data found in 'raw_feedback' table. Please ensure your database has training data.")
    sys.exit(1)

preprocessor = TextPreprocessor()
data["clean_text"] = data["feedback_text"].apply(preprocessor.clean_text)

# TF-IDF
vectorizer = TfidfVectorizer(ngram_range=(1,2))
X = vectorizer.fit_transform(data["clean_text"])
y = data["sentiment"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Model
model = RandomForestClassifier(n_estimators=100)
model.fit(X_train, y_train)

# Evaluation
pred = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, pred))

# Save artifacts
pickle.dump(model, open("models/sentiment_model.pkl", "wb"))
pickle.dump(vectorizer, open("models/tfidf_vectorizer.pkl", "wb"))
