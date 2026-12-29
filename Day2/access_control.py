from datetime import datetime, timedelta

# 1. Documents with metadata - allowed_roles + last_synced_at
DOCUMENTS = [
    {
        "id": "hr_policy.pdf",
        "text": "The salary revision cycle is annual. Source: hr_policy.pdf p.4",
        "allowed_roles": ["hr"],
        "last_synced_at": datetime.now() - timedelta(hours=30),  # 30 hours old - refresh venum!
    },
    {
        "id": "leave_policy.pdf",
        "text": "Employees get 12 days leave per year.",
        "allowed_roles": ["all"],
        "last_synced_at": datetime.now() - timedelta(hours=2),  # fresh
    },
]

# 2. Celery Beat maari - 24 hours ku mela aana document ah refresh pannu
def refresh_stale_documents():
    for doc in DOCUMENTS:
        age = datetime.now() - doc["last_synced_at"]
        if age > timedelta(hours=24):
            print(f"REFRESH: {doc['id']} is {age} old - re-syncing...")
            doc["last_synced_at"] = datetime.now()
            print(f"  -> Updated to {doc['last_synced_at']}")

# 3. Retrieval time la ye filter pannu - idhu dhaan security!
def search(query, user_role):
    refresh_stale_documents()
    for doc in DOCUMENTS:
        if "salary" in query.lower() and "salary" in doc["text"].lower():
            # Role check - chunk level la ye!
            if "all" in doc["allowed_roles"] or user_role in doc["allowed_roles"]:
                return doc["text"]
            else:
                return "I don't know."
    return "I don't know."

# 4. Test - Expected Output maariye!
print("=== TEST ===")
print("Role: employee ->", search("What is salary revision cycle?", "employee"))
print("Role: hr ->", search("What is salary revision cycle?", "hr"))
print("\nFreshness check:")
for d in DOCUMENTS:
    print(d["id"], "last_synced_at:", d["last_synced_at"])