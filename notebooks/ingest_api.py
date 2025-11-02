import praw
from pymongo import MongoClient
from tqdm import tqdm
import sys # Import sys for cleaner error messages

# --- 1. MongoDB Setup and Indexing ---
# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["sentiment_v1"]
collection = db["posts"]

# CRUCIAL UPDATE: Ensure 'reddit_id' is a unique index.
# This prevents duplicate posts from being inserted if the script is run multiple times.
try:
    collection.create_index("reddit_id", unique=True)
except Exception as e:
    # This might fail if the index already exists or if existing duplicates are present.
    # In most cases, it just means the index is already set, so we can ignore the error
    # or print a warning if it's not a common 'index already exists' error.
    pass # Index is likely already created, proceeding with script

# --- 2. Reddit Connection ---
# Reddit credentials
reddit = praw.Reddit(
    client_id="Xce4sx_L-it775jGzkXK2g",
    client_secret="9QjOggcfUBlmfa3EdeBeIyTkT8Xx6A",
    user_agent="script:sentiment_analysis:v1.0 (by u/Main_Toe_4163)"
)

# --- 3. Data Collection ---
print("Starting data collection...")

# Collect posts
# The time filter is set to 'month' here to test the duplicate skipping on a known pool
fetched_submissions = reddit.subreddit("worldnews+USnews+Geopolitics").new(limit=10000)
inserted_count = 0
skipped_count = 0

for submission in tqdm(fetched_submissions, desc="Inserting Posts"):
    post = {
        # The key we use to check for duplicates
        "reddit_id": submission.id, 
        "text": submission.title + " " + submission.selftext,
        "created_at": submission.created_utc,
        "source": "reddit"
    }

    # CRITICAL FIX: Use update_one with upsert=True
    # Query: {"reddit_id": submission.id} checks if the post exists
    # $set: updates the text if the post already exists
    # $setOnInsert: sets the created_at/source ONLY if a NEW document is inserted
    result = collection.update_one(
        {"reddit_id": submission.id},
        {
            "$set": {"text": post["text"]},
            "$setOnInsert": {"created_at": post["created_at"], "source": post["source"]}
        },
        upsert=True
    )

    if result.upserted_id is not None:
        inserted_count += 1
    else:
        # The post was found (skipped) or updated
        skipped_count += 1
        
print("\n✅ Data collection complete!")
print(f"   Total Posts Inserted: {inserted_count}")
print(f"   Total Duplicates Skipped/Updated: {skipped_count}")