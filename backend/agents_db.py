import os
from crewai import Agent
from langchain_openai import ChatOpenAI
from tools.sqlite_tool import SQLiteQueryTool

class DatabaseAgents:
    def __init__(self, db_path: str):
        self.llm = ChatOpenAI(
            model="google/gemma-3-4b",
            openai_api_base=os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1"),
            openai_api_key=os.getenv("LM_STUDIO_API_KEY", "lm-studio"),
            temperature=0,
            streaming=False,
        )

        self.db_tool = SQLiteQueryTool(db_path)

    def db_agent(self) -> Agent:
        return Agent(
            role="Database Analyst",
            goal="Answer user questions by querying the SQLite/MySql database.",
            backstory="You are an expert data analyst who writes SQL queries to fetch accurate information.",
            llm=self.llm,
            tools=[self.db_tool],
            verbose=True
        )
