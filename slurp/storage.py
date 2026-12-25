"""Data storage and user memory (SQLite, with profiles and lists kept as JSON)."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB = Path("data/slurp.db")


class Storage:
    def __init__(self, path: Path | str = DEFAULT_DB):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS personas (
                    id TEXT PRIMARY KEY, profile TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS studies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, feature TEXT,
                    description TEXT, mode TEXT);
                CREATE TABLE IF NOT EXISTS responses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, study_id INTEGER, persona_id TEXT,
                    result TEXT NOT NULL);
            """)

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path)
        try:
            with db:
                yield db
        finally:
            db.close()

    def save_personas(self, personas: list[dict]) -> None:
        with self._connect() as db:
            db.executemany("INSERT OR REPLACE INTO personas VALUES (?, ?)",
                           [(p["id"], json.dumps(p)) for p in personas])

    def list_personas(self, segments: list[str] | None = None) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT profile FROM personas ORDER BY rowid").fetchall()
        people = [json.loads(r[0]) for r in rows]
        return [p for p in people if segments is None or p["segment"] in segments]

    def save_study(self, feature: str, description: str, mode: str, results: list[dict]) -> int:
        """Store a study. The saved responses are what each user remembers next time."""
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as db:
            study_id = db.execute(
                "INSERT INTO studies (created, feature, description, mode) VALUES (?, ?, ?, ?)",
                (now, feature, description, mode)).lastrowid
            db.executemany(
                "INSERT INTO responses (study_id, persona_id, result) VALUES (?, ?, ?)",
                [(study_id, r["persona_id"], json.dumps(r)) for r in results])
        return study_id

    def recall(self, persona_id: str, limit: int = 3) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                """SELECT s.feature, r.result FROM responses r JOIN studies s ON s.id = r.study_id
                   WHERE r.persona_id = ? ORDER BY r.id DESC LIMIT ?""",
                (persona_id, limit)).fetchall()
        memories = []
        for feature, raw in rows:
            result = json.loads(raw)
            memories.append({"feature": feature, "rating": result["rating"],
                             "comment": result["comment"]})
        return memories

    def list_studies(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT id, created, feature, description, mode FROM studies ORDER BY id DESC").fetchall()
        return [dict(zip(("id", "created", "feature", "description", "mode"), r)) for r in rows]

    def study_results(self, study_id: int) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT result FROM responses WHERE study_id = ? ORDER BY id",
                              (study_id,)).fetchall()
        return [json.loads(r[0]) for r in rows]

    def reset(self) -> None:
        with self._connect() as db:
            for table in ("personas", "studies", "responses"):
                db.execute(f"DELETE FROM {table}")
