# Intelligent Customer Feedback Analysis System

## 📌 Project Overview
An end-to-end NLP & Machine Learning based system to analyze customer feedback. It automatically determines:
1.  **Sentiment**: Positive, Negative, or Neutral.
2.  **Issue Category**: Payment, Technical, Access, or General.
3.  **Priority**: High, Medium, or Low based on sentiment and issue severity.
4.  **Recommended Action**: Suggested steps for the support team.

Built with **FastAPI**, **Scikit-Learn**, and **NLTK**, designed for a 6-day implementation cycle.

---

## 🚀 Key Features
- **NLP Pipeline**: Text cleaning, stopword removal, lemmatization.
- **ML Model**: TF-IDF Vectorization + Sentiment Classifier (Logistic Regression/Random Forest).
- **Hybrid Logic**: Combines ML predictions with rule-based keyword detection for high accuracy.
- **REST API**: Fast and efficiently exposes analysis capabilities via HTTP.

---

## 🛠️ Project Structure
```
feedback_analysis_project/
├── app/
│   ├── main.py                 # API Entry Point
│   ├── schemas.py              # Pydantic Data Models
│   └── services/               # Core Logic Modules
│       ├── text_preprocessing.py
│       ├── feature_extraction.py
│       ├── sentiment_model.py
│       ├── issue_detector.py
│       └── priority_engine.py
├── data/                       # Datasets
├── models/                     # Trained .pkl Models
├── notebooks/                  # Training Scripts/Notebooks
├── tests/                      # API Tests
├── requirements.txt            # Dependencies
└── steps.txt                   # Execution Roadmap
```

---

## ⚙️ Setup & Installation

1.  **Clone the repository**
2.  **Create Virtual Environment**
    ```bash
    python -m venv .venv
    .venv\Scripts\activate
    ```
3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Run the API**
    ```bash
    uvicorn app.main:app --reload
    ```
    Access docs at: `http://127.0.0.1:8000/docs`

---

## 🧪 Usage Examples

**Endpoint:** `POST /feedback/analyze`

**Request:**
```json
{
  "feedback_text": "I was charged twice for my subscription! This is terrible."
}
```

**Response:**
```json
{
  "sentiment": "NEGATIVE",
  "confidence": 0.89,
  "issue_category": "PAYMENT",
  "priority": "HIGH",
  "recommended_action": "Immediate support intervention"
}
```

---

## 📅 6-Day Execution Plan
See `steps.txt` for the detailed daily breakdown of the implementation.
