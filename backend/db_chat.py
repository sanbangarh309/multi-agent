import os
import pymysql
import re
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="google/gemma-3-4b",
    openai_api_base=os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1"),
    openai_api_key=os.getenv("LM_STUDIO_API_KEY", "lm-studio"),
    temperature=0
)

DB_NAME = os.getenv("DB_DATABASE", "default")

def get_conn():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", 33061)),
        user=os.getenv("DB_USERNAME", "root"),
        password=os.getenv("DB_PASSWORD", "secret"),
        database=os.getenv("DB_DATABASE", "default"),
        cursorclass=pymysql.cursors.Cursor,
    )

def get_db_schema():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()

    schema = []
    for (table,) in tables:
        cursor.execute(f"DESCRIBE `{table}`")
        columns = cursor.fetchall()
        cols = ", ".join([col[0] for col in columns])
        schema.append(f"{table}({cols})")

    conn.close()
    return "\n".join(schema)

def clean_sql(text: str) -> str:
    text = text.strip()

    # Remove ```sql ... ``` fences
    text = re.sub(r"^```sql", "", text, flags=re.IGNORECASE).strip()
    text = re.sub(r"^```", "", text).strip()
    text = re.sub(r"```$", "", text).strip()

    # Remove leading 'SQL:' if model adds it
    text = re.sub(r"^sql\s*:\s*", "", text, flags=re.IGNORECASE).strip()

    # Remove trailing semicolon
    text = text.rstrip(";").strip()
    return text

def ask_db(question: str, allow_write: bool = False):
    schema = get_db_schema()

    mode_rules = """
Allowed SQL:
- SELECT only.
""" if not allow_write else """
Allowed SQL:
- SELECT
- INSERT
- UPDATE
- DELETE

Rules:
- NEVER use DROP, ALTER, TRUNCATE.
- Always include a WHERE clause for UPDATE and DELETE.
"""

    prompt = f"""
You are a MySQL expert.

Database name: {DB_NAME}

Database schema:
{schema}

User question:
{question}

{mode_rules}

IMPORTANT:
- Always use the correct database name: {DB_NAME}
- Do NOT use placeholders like 'your_database_name'
- Return only SQL. No explanation.
"""

    raw = llm.invoke(prompt).content
    sql = clean_sql(raw)
    sql_lc = sql.lower().lstrip()

    forbidden = ["drop", "alter", "truncate"]
    if any(word in sql_lc for word in forbidden):
        return {"error": "Forbidden SQL", "sql": sql}

    # if not allow_write and not sql_lc.startswith("select"):
    #     return {"error": "Only SELECT queries are allowed", "sql": sql}

    if allow_write and sql_lc.startswith(("update", "delete")) and " where " not in sql_lc:
        return {"error": "UPDATE/DELETE must include WHERE", "sql": sql}

    conn = get_conn()
    cursor = conn.cursor()

    try:
        cursor.execute(sql)
        if sql.lower().startswith("select"):
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            result = {"columns": columns, "rows": rows}
        else:
            conn.commit()
            result = {"affected_rows": cursor.rowcount}

    except Exception as e:
        conn.close()
        return {"error": str(e), "sql": sql}

    conn.close()

    if "how many tables" in question.lower():
        sql = "SHOW TABLES"
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(sql)
        tables = cursor.fetchall()
        conn.close()

        return {
            "sql": sql,
            "columns": ["Tables"],
            "rows": tables,
            "count": len(tables)
        }

    return {"sql": sql, **result}
