# spam_detector.py
import unittest
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import joblib
import os

# ---------- Model utilities ----------
def load_model():
    """Load pre-trained vectorizer and model, or train and save if not present."""
    if os.path.exists('model_vectorizer.pkl') and os.path.exists('model_nb.pkl'):
        vectorizer = joblib.load('model_vectorizer.pkl')
        model = joblib.load('model_nb.pkl')
    else:
        # Train model
        df = pd.read_csv('data/sms.tsv', sep='\t', header=None, names=['label', 'message'])
        df['label_num'] = df['label'].map({'ham': 0, 'spam': 1})

        vectorizer = CountVectorizer(stop_words='english')
        X = vectorizer.fit_transform(df['message'])
        y = df['label_num']

        model = MultinomialNB()
        model.fit(X, y)

        joblib.dump(vectorizer, 'model_vectorizer.pkl')
        joblib.dump(model, 'model_nb.pkl')

    return vectorizer, model

def predict_message(text):
    """Return 'Spam' or 'Ham' for the given message."""
    vectorizer, model = load_model()
    text_vec = vectorizer.transform([text])
    prediction = model.predict(text_vec)[0]
    return "Spam" if prediction == 1 else "Ham"

def predict_with_confidence(text):
    """Return (label, confidence_percentage) for the given message."""
    vectorizer, model = load_model()
    text_vec = vectorizer.transform([text])
    prob = model.predict_proba(text_vec)[0]
    prediction = model.predict(text_vec)[0]
    confidence = max(prob) * 100
    result = "Spam" if prediction == 1 else "Ham"
    return result, round(confidence, 2)


# ---------- Unit tests ----------
class TestSpamDetector(unittest.TestCase):

    def test_basic_prediction(self):
        self.assertEqual(predict_message("WINNER! You have won a free prize!"), "Spam")
        self.assertEqual(predict_message("Hey, are you coming to the party tonight?"), "Ham")

    def test_confidence(self):
        result, confidence = predict_with_confidence("Congratulations! Claim your prize now")
        self.assertEqual(result, "Spam")
        self.assertGreater(confidence, 60)

    def test_empty_message(self):
        result = predict_message("")
        self.assertEqual(result, "Ham")


if __name__ == '__main__':
    unittest.main()