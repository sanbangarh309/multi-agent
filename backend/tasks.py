from crewai import Task, Agent
from textwrap import dedent
from datetime import datetime
import json

from log_manager import append_event, outputs, outputs_lock, Event
from models import BusinessareaInfo, BusinessareaInfoList


class ResearchTasks():

    def __init__(self, input_id):
        self.input_id = input_id

    def append_event_callback(self, task_output):
        try:
            raw = task_output.exported_output
            append_event(self.input_id, raw)
        except Exception:
            append_event(self.input_id, "Task completed")
            return

        # ✅ Try to parse JSON if output is string
        data = raw
        if isinstance(raw, str):
            try:
                data = json.loads(raw)
            except Exception:
                data = None

        # ✅ If this looks like final structured output, save it and mark COMPLETE
        if isinstance(data, dict) and "businessareas" in data:
            with outputs_lock:
                outputs[self.input_id].status = "COMPLETE"
                outputs[self.input_id].result = data
                outputs[self.input_id].events.append(
                    Event(timestamp=datetime.now(), data="Crew complete (callback)")
                )

    def manage_research(self, agent: Agent, technologies: list[str], businessareas: list[str], tasks: list[Task]):
        return Task(
            description=dedent(f"""
            Based on the list of technologies {technologies} and the business areas {businessareas},
            combine the results from the Research Agent and produce a final JSON object.

            STRICT RULES:
            - Output ONLY valid JSON. No explanations, no markdown, no extra text.
            - Do NOT include "Final Answer:", "Thought:", or any other commentary.
            - If real URLs are not found, return "MISSING".
            - NEVER use placeholder strings like "string", "string1", "string2".
            - The output must be a single JSON object with this shape:
            {{
                "businessareas": [
                {{
                    "technology": "...",
                    "businessarea": "...",
                    "blog_articles_urls": ["..."],
                    "youtube_interview_urls": [{{ "name": "...", "url": "..." }}]
                }}
                ]
            }}
            """),
            agent=agent,
            expected_output=dedent("""
A JSON object with key "businessareas" containing structured results for each technology and business area.
"""),
            callback=self.append_event_callback,
            context=tasks,
            output_json=BusinessareaInfoList
        )

    def technology_research(self, agent: Agent, technology: str, businessareas: list[str]):
        return Task(
        description=dedent(f"""
Research the business areas {businessareas} for the {technology} technology.

IMPORTANT EXECUTION RULES:
- Perform EXACTLY ONE web search using the Search tool for each business area.
- Perform EXACTLY ONE YouTube search for each business area.
- Use the first reasonable results you find.
- Do NOT repeat any search query.
- Do NOT retry if results are incomplete.
- Do NOT attempt alternative queries.
- After the first attempt, STOP and return best-effort results.

OUTPUT RULES:
- Return ONLY valid JSON.
- Do NOT include Thought, Action, or commentary.
- If some fields are missing, return "MISSING".
- Do NOT use placeholder strings like "string" or "example.com".

JSON shape:
{{
  "technology": "{technology}",
  "businessarea": "<business area>",
  "blog_articles_urls": ["..."],
  "youtube_interview_urls": [{{ "name": "...", "url": "..." }}]
}}
"""),
        agent=agent,
        expected_output="A JSON object with research results.",
        callback=self.append_event_callback,
        output_json=BusinessareaInfo,
        async_execution=True
    )
