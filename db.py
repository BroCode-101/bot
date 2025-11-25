from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime
import csv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("MONGO_DB_NAME", "expense_bot")
COLLECTION_NAME = "messages"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

def init_db():
    pass

def save_messages(user_id, category, amount):
    data = {
        "user_id": str(user_id),
        "category": category,
        "amount": float(amount),
        "timestamp": datetime.now().isoformat()
    }
    collection.insert_one(data)

def delete_user_messages(user_id):
    collection.delete_many({"user_id": str(user_id)})

def get_user_messages(user_id):
    cursor = collection.find({"user_id": str(user_id)}, {"_id": 0})
    return list(cursor)

def export_user_messages_to_csv(user_id):
    base_path = os.path.dirname(os.path.abspath(__file__))
    filename = os.path.join(base_path, f"user_{user_id}_expenses.csv")

    rows = get_user_messages(user_id)

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Category", "Amount", "Timestamp"])

        for item in rows:
            writer.writerow([
                item["category"],
                item["amount"],
                item["timestamp"]
            ])

    return filename
