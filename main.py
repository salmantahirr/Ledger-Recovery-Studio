"""Disposable library circulation database. No input database is touched."""
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE book(id INTEGER PRIMARY KEY,title TEXT NOT NULL);
CREATE TABLE loan(id INTEGER PRIMARY KEY,book_id INTEGER NOT NULL REFERENCES book,
                 member TEXT NOT NULL,returned INTEGER NOT NULL DEFAULT 0 CHECK(returned IN (0,1)));
CREATE UNIQUE INDEX active ON loan(book_id) WHERE returned=0;
"""
QUERY = "SELECT member FROM loan WHERE book_id=? AND returned=0"

def exercise():
    with TemporaryDirectory() as tmp:
        db = sqlite3.connect(Path(tmp)/"desk.db")
        db.executescript(SCHEMA)
        with db:
            db.executemany("INSERT INTO book VALUES (?,?)", [(n, f"Volume {n}") for n in range(1,1001)])
            db.executemany("INSERT INTO loan(book_id,member) VALUES (?,?)", [(n,"demo") for n in range(1,801)])
        for key in [4,1001]:
            try:
                with db:
                    db.execute("INSERT INTO loan(book_id,member) VALUES (?,?)",(key,"second"))
            except sqlite3.IntegrityError as exc:
                print("Refused",key,str(exc))
            else:
                raise AssertionError("Unexpected loan")
        plan = db.execute("EXPLAIN QUERY PLAN "+QUERY,(4,)).fetchone()[-1]
        assert "active" in plan
        print(plan)
        backup = sqlite3.connect(Path(tmp)/"backup.db")
        db.backup(backup)
        with db:
            db.execute("UPDATE loan SET returned=1 WHERE book_id=4")
            db.execute("INSERT INTO loan(book_id,member) VALUES(4,'next')")
        assert db.execute(QUERY,(4,)).fetchone()==("next",)
        restored = sqlite3.connect(":memory:")
        backup.backup(restored)
        assert restored.execute("PRAGMA integrity_check").fetchone()==("ok",)
        assert restored.execute("PRAGMA foreign_key_check").fetchall()==[]
        assert restored.execute(QUERY,(4,)).fetchone()==("demo",)
        print("Restored original member. Integrity and references OK.")
        for con in (restored,backup,db):
            con.close()

if __name__=="__main__":
    exercise()
