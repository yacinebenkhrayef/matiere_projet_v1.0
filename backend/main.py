from fastapi import FastAPI
from pydantic import BaseModel
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
import pickle

# -------- INITIALIZATION --------
app = FastAPI(title="Sentiment API", version="1.0")

MODEL_PATH = "models/lstm_v1.h5"
TOKENIZER_PATH = "models/tokenizer_v1.pkl"

# Load model + tokenizer
model = load_model(MODEL_PATH)
with open(TOKENIZER_PATH, "rb") as f:
    tokenizer = pickle.load(f)

# -------- DATA SCHEMA --------
class TextRequest(BaseModel):
    text: str

# -------- ROUTES --------
@app.get("/status")
def status():
    return {"status": "✅ API is running", "model": "LSTM_v1"}

@app.post("/predict")
def predict(request: TextRequest):
    text = request.text
    seq = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=100)
    pred = model.predict(padded)[0][0]
    sentiment = "positive" if pred > 0.5 else "negative"
    return {
        "text": text,
        "sentiment": sentiment,
        "confidence": float(pred)
    }

@app.post("/predict_batch")
def predict_batch(requests: list[TextRequest]):
    texts = [r.text for r in requests]
    seqs = tokenizer.texts_to_sequences(texts)
    padded = pad_sequences(seqs, maxlen=100)
    preds = model.predict(padded).flatten()
    results = []
    for text, p in zip(texts, preds):
        results.append({
            "text": text,
            "sentiment": "positive" if p > 0.5 else "negative",
            "confidence": float(p)
        })
    return {"results": results}
