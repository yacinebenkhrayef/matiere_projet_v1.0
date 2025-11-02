import pandas as pd
from pymongo import MongoClient

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["sentiment_v1"]
collection = db["posts"]

# Load data into a DataFrame, remove duplicates, and filter out short texts
df = pd.DataFrame(list(collection.find()))
df.drop_duplicates(subset="text", inplace=True)
df = df[df["text"].str.len() > 10]
collection.delete_many({})
collection.insert_many(df.to_dict("records"))
