# train_lstm.py
import pandas as pd, pickle
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from sklearn.metrics import classification_report, confusion_matrix
from lstm_model import create_lstm
import numpy as np

# Load data
train = pd.read_csv("data/train_v1.csv")
val = pd.read_csv("data/val_v1.csv")

with open("models/tokenizer_v1.pkl", "rb") as f:
    tokenizer = pickle.load(f)

X_train = pad_sequences(tokenizer.texts_to_sequences(train["clean_text"]), maxlen=100)
y_train = train["label"].values

X_val = pad_sequences(tokenizer.texts_to_sequences(val["clean_text"]), maxlen=100)
y_val = val["label"].values

# Model
model = create_lstm(vocab_size=10000)
es = EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True)
mc = ModelCheckpoint("models/lstm_v1.h5", save_best_only=True)

history = model.fit(X_train, y_train, validation_data=(X_val, y_val),
                    epochs=10, batch_size=64, callbacks=[es, mc])

# Evaluate
y_pred = (model.predict(X_val) > 0.5).astype(int)
print(classification_report(y_val, y_pred))

# Save report
with open("reports/lstm_v1_report.md", "w") as f:
    f.write(str(confusion_matrix(y_val, y_pred)))
    f.write("\n")
    f.write(str(classification_report(y_val, y_pred)))

print("✅ Model trained and saved!")



