import sqlite3, json

def conn():
    c = sqlite3.connect("docs.db")
    c.execute("""CREATE TABLE IF NOT EXISTS documents(
        id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT, doc_type TEXT,
        date TEXT, reference_no TEXT, subject TEXT, full_text TEXT, summary_json TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    return c

def save(filename, meta, text, summary):
    c = conn()
    c.execute("INSERT INTO documents(filename,doc_type,date,reference_no,subject,full_text,summary_json) VALUES(?,?,?,?,?,?,?)",
              (filename, meta["doc_type"], meta["date"], meta["reference_no"], meta["subject"],
               text, json.dumps(summary, ensure_ascii=False)))
    c.commit()

def search(keyword):
    return conn().execute(
        "SELECT id, filename, doc_type, date, subject FROM documents WHERE full_text LIKE ? OR subject LIKE ?",
        (f"%{keyword}%", f"%{keyword}%")).fetchall()