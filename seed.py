from app import get_db

db = get_db()
db.execute(
    "INSERT INTO projects (title, summary, description, tools, link) VALUES (?, ?, ?, ?, ?)",
    ("Test project", "A short summary of the project.",
     "Longer description goes here.\nSecond line.", "Python, Flask", ""),
)
db.commit()
db.close()
print("Done")