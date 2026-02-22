import os

from langchain_openai import ChatOpenAI
from log_manager import append_event
from agents import ResearchAgents
from tasks import ResearchTasks
from crewai import Crew

class TechnologyResearchCrew:
    def __init__(self, input_id: str):
        self.input_id = input_id
        self.crew = None

        # ✅ Use Ollama instead of OpenAI
        self.llm = ChatOpenAI(
            model="google/gemma-3-4b",
            openai_api_base=os.getenv("LM_STUDIO_BASE_URL", "http://localhost:1234/v1"),
            openai_api_key=os.getenv("LM_STUDIO_API_KEY", "lm-studio"),
            temperature=0,
            streaming=False,
        )

    def setup_crew(self, technologies: list[str], businessareas: list[str]):
        print(f"""Setting up crew for
        {self.input_id} with technologies {technologies}
        and businessareas {businessareas}""")

        agents = ResearchAgents(llm=self.llm)  # pass llm into agents class

        research_manager = agents.research_manager(technologies, businessareas)
        research_agent = agents.research_agent()

        tasks = ResearchTasks(input_id=self.input_id)

        technology_research_tasks = [
            tasks.technology_research(research_agent, technology, businessareas)
            for technology in technologies
        ]

        manage_research_task = tasks.manage_research(
            research_manager, technologies, businessareas, technology_research_tasks)

        self.crew = Crew(
            agents=[research_manager, research_agent],
            tasks=[*technology_research_tasks, manage_research_task],
            verbose=2,
            max_iter=1,
            process="sequential"
        )

    def kickoff(self):
        if not self.crew:
            print(f"""Crew not found for
            {self.input_id}""")
            return

        append_event(self.input_id, "CREW STARTED")

        try:
            print(f"""Running crew for
            {self.input_id}""")
            results = self.crew.kickoff()
            append_event(self.input_id, "CREW COMPLETED")
            return results

        except Exception as e:
            append_event(self.input_id, "CREW FAILED")
            return str(e)
