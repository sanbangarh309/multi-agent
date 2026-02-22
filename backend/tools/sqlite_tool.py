import sqlite3

class SQLiteQueryTool:
    name = "sqlite_query_tool"
    description = "Run read-only SQL queries on the local SQLite database to answer user questions."

    def __init__(self, db_path: str):
        self.db_path = db_path

    def run(self, query: str) -> str:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(query)

            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]

            conn.close()

            return {
                "columns": columns,
                "rows": rows
            }
        except Exception as e:
            return f"SQL Error: {str(e)}"
