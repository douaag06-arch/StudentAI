
import os
from pymongo import MongoClient
from dotenv import load_dotenv

from datetime import datetime, timezone
from pymongo import DESCENDING

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

if not MONGODB_URI:
    raise ValueError("MONGODB_URI est absente du fichier .env")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000
)

# Vérifier la connexion
client.admin.command("ping")

# Base de données StudentAI
db = client["studentai_db"]

# Collection des conversations
conversations_collection = db["conversations"]



# Index pour retrouver rapidement les conversations d'un étudiant
conversations_collection.create_index(
    [("student_id", 1), ("updated_at", DESCENDING)]
)

conversations_collection.create_index(
    [("student_id", 1), ("conversation_id", 1)],
    unique=True
)


def save_message(
    student_id,
    conversation_id,
    role,
    content,
    course_id=None,
    title=None
):
    """Enregistre un message dans une conversation."""

    now = datetime.now(timezone.utc)

    new_conversation = {
        "conversation_id": conversation_id,
        "student_id": str(student_id),
        "course_id": str(course_id) if course_id else None,
        "title": title or "Nouvelle conversation",
        "created_at": now,
        "updated_at": now,
        "messages": []
    }

    update_fields = {
        "updated_at": now
    }

    if course_id is not None:
        update_fields["course_id"] = str(course_id)

    conversations_collection.update_one(
        {
            "student_id": str(student_id),
            "conversation_id": conversation_id
        },
        {
            "$setOnInsert": new_conversation,
            "$set": update_fields,
            "$push": {
                "messages": {
                    "role": role,
                    "content": content,
                    "timestamp": now
                }
            }
        },
        upsert=True
    )


def get_student_conversations(student_id):
    """Récupère les conversations d'un étudiant."""

    return list(
        conversations_collection.find(
            {"student_id": str(student_id)},
            {"_id": 0}
        ).sort("updated_at", DESCENDING)
    )


def get_conversation(student_id, conversation_id):
    """Récupère une conversation précise."""

    return conversations_collection.find_one(
        {
            "student_id": str(student_id),
            "conversation_id": conversation_id
        },
        {"_id": 0}
    )
