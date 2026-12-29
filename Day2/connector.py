import os

def list_drive_files(folder="."):
    """Google Drive files().list maariye - inga local folder la irukura 10 files list pandrom"""
    files = []
    for name in os.listdir(folder):
        files.append({"name": name, "mimeType": "application/octet-stream", "id": name})
    return files[:10]

def list_jira_tickets():
    """Jira REST + JQL maariye demo"""
    return [{"key": f"PROJ-{i}", "summary": f"Ticket {i}", "status": "Open"} for i in range(1, 11)]

if __name__ == "__main__":
    print("=== Google Drive (10 items) ===")
    for f in list_drive_files():
        print(f)

    print("\n=== Jira (10 items) ===")
    for t in list_jira_tickets():
        print(t)