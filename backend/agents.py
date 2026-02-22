import os
from typing import List
from crewai import Agent
from langchain_openai import ChatOpenAI
from crewai_tools import SerperDevTool
from tools.youtube_search_tools import YoutubeVideoSearchTool


class ResearchAgents():

    def __init__(self, llm=None):
        self.searchInternetTool = SerperDevTool()
        self.youtubeSearchTool = YoutubeVideoSearchTool()
        self.llm = ChatOpenAI(
            model="google/gemma-3-4b",
            openai_api_base=os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1"),
            openai_api_key=os.getenv("LM_STUDIO_API_KEY", "lm-studio"),
            temperature=0,
            streaming=False,
        )

    def research_manager(self, technologies: List[str], businessareas: List[str]) -> Agent:
        return Agent(
            role="Research Manager",
            goal=f"Combine research results into final JSON for tech={technologies}, areas={businessareas}. Return JSON only. Use 'MISSING' if data absent.",
            backstory="Compiles results into final JSON.",
            llm=self.llm,
            tools=[],
            verbose=False,
            allow_delegation=False,
            max_execution_time=20
        )
    def research_agent(self) -> Agent:
        return Agent(
            role="Research Agent",
            goal="Find blog articles for given technology and business areas. Return JSON only.",
            backstory="Web research specialist.",
            tools=[self.searchInternetTool],
            llm=self.llm,
            verbose=False
        )

