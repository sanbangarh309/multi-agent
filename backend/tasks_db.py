from crewai import Task

class DatabaseTasks:
    def answer_question(self, agent, question: str):
        return Task(
            description=f"""
You are given access to a SQLite database.
User question: "{question}"

Steps:
1. Identify which tables and columns are relevant.
2. Write a SQL SELECT query (read-only).
3. Use the sqlite_query_tool to run the query.
4. Convert the result into a clear human-readable answer.
""",
            agent=agent,
            expected_output="A clear answer to the user's question with actual data from the database."
        )
