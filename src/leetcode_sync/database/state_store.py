import sqlite3
from pathlib import Path


class StateStore:

    def __init__(self, db_path="leetcode_sync.db"):
        self.db_path = Path(db_path)

        self.create_table()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def create_table(self):

        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS submissions (
                    submission_id TEXT PRIMARY KEY,
                    problem_name TEXT NOT NULL,
                    problem_slug TEXT NOT NULL,
                    language TEXT,
                    status TEXT NOT NULL,
                    sync_status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def is_processed(self, submission_id):

        with self.get_connection() as connection:

            result = connection.execute(
                """
                SELECT submission_id
                FROM submissions
                WHERE submission_id = ?
                AND sync_status = 'completed'
                """,
                (str(submission_id),),
            ).fetchone()

            return result is not None

    def save_submission(self, submission):

        with self.get_connection() as connection:

            connection.execute(
                """
                INSERT OR IGNORE INTO submissions (
                    submission_id,
                    problem_name,
                    problem_slug,
                    language,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    str(submission["submission_id"]),
                    submission["problem_name"],
                    submission["problem_slug"],
                    submission.get("language"),
                    submission["status"],
                ),
            )

    def mark_completed(self, submission_id):

        with self.get_connection() as connection:

            connection.execute(
                """
                UPDATE submissions
                SET sync_status = 'completed'
                WHERE submission_id = ?
                """,
                (str(submission_id),),
            )

    def get_pending_submissions(self):

        with self.get_connection() as connection:

            cursor = connection.execute("""
                SELECT *
                FROM submissions
                WHERE sync_status = 'pending'
                """)

            return cursor.fetchall()
