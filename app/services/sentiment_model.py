from textblob import TextBlob

class SentimentModel: 
    def __init__(self):
        pass

    def predict(self, text: str):
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        
        if polarity > 0.05:
            sentiment = "POSITIVE"
        elif polarity < -0.05:
            sentiment = "NEGATIVE"
        else:
            sentiment = "NEUTRAL"
            
        confidence = abs(polarity)
        if confidence == 0:
            confidence = 0.5
            
        return sentiment, confidence
