import time
import json
import os
from datetime import datetime
from app.firebase_client import db


def start_backup_service():

    while True:
        try:
            # Get transactions from Firestore
            transactions_ref = db.collection("transactions")
            docs = transactions_ref.stream()

            data = []

            for doc in docs:
                data.append(doc.to_dict())

            # Create backup folder if it does not exist
            if not os.path.exists("backups"):
                os.makedirs("backups")

            # Create timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            filename = f"backups/backup_{timestamp}.json"

            # Save backup
            with open(filename, "w") as f:
                json.dump(data, f, indent=4)

            print(f"Backup created: {filename}")

        except Exception as e:
            print("Backup error:", e)

        # Wait 24 hours
        time.sleep(86400)