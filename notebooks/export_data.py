import pymongo
import pandas as pd

# --- Configuration (UPDATE THESE) ---
MONGO_URI = "mongodb://localhost:27017/" # Matches your MongoClient URI
DATABASE_NAME = "sentiment_v1"  # Matches your db = client["..."]
COLLECTION_NAME = "posts"  # Matches your collection = db["..."]
OUTPUT_FILE = "data/raw/posts.csv" 
# --- End Configuration ---

def export_mongodb_to_csv():
    """Connects to MongoDB, retrieves all documents, and saves them to a CSV."""
    try:
        # 1. Connect to MongoDB
        client = pymongo.MongoClient(MONGO_URI)
        db = client[DATABASE_NAME]
        collection = db[COLLECTION_NAME]

        print(f"✅ Connected to MongoDB: {DATABASE_NAME}.{COLLECTION_NAME}")

        # 2. Fetch all documents
        # .find({}) retrieves all documents. We convert the cursor to a list.
        data_cursor = collection.find({})
        data_list = list(data_cursor)
        
        if not data_list:
            print("⚠️ The collection is empty. Exporting an empty file.")
            # Create a DataFrame with the expected columns even if empty
            df = pd.DataFrame(columns=['_id', 'text', 'other_field']) 
        else:
            # 3. Convert to Pandas DataFrame
            df = pd.DataFrame(data_list)
        
            # Drop the MongoDB '_id' column if you don't need it
            if '_id' in df.columns:
                df = df.drop(columns=['_id'])

        # Create the data/raw directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
        
        # 4. Save to CSV
        df.to_csv(OUTPUT_FILE, index=False)

        print(f"✅ Successfully exported {len(df)} documents to {OUTPUT_FILE}")

    except Exception as e:
        print(f"❌ An error occurred during MongoDB export: {e}")
    finally:
        if 'client' in locals() and client:
            client.close()
            print("Connection closed.")

if __name__ == "__main__":
    export_mongodb_to_csv()