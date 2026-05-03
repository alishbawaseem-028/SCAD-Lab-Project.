from flask import Flask, render_template, request, jsonify
import threading
import os
from testing import predict_with_confidence  # Make sure this import works

app = Flask(__name__)

# Threaded Prediction (note: join() makes it synchronous, but kept as is)
def threaded_predict(text):
    result = None
    confidence = None

    def prediction_task():
        nonlocal result, confidence
        result, confidence = predict_with_confidence(text)

    thread = threading.Thread(target=prediction_task)
    thread.start()
    thread.join()
    return result, confidence

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    message = request.form.get('message', '').strip()

    if not message:
        return jsonify({"error": "Please enter a message!"}), 400

    label, confidence = threaded_predict(message)

    return jsonify({
        "input_message": message,
        "prediction": label,
        "confidence": f"{confidence}%"
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    app.run(host="0.0.0.0", port=port)
