from flask import Flask, jsonify, request, abort
from uuid import uuid4
from threading import Thread
from crews import TechnologyResearchCrew
from log_manager import append_event, outputs, outputs_lock, Event
from datetime import datetime
import json
from flask_cors import CORS
from db_chat import ask_db
from utils.normalize_crew_result import normalize_crew_result

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Simple in-memory cache
RESULT_CACHE = {}

RESULT_CACHE = {}

def make_cache_key(technologies, businessareas):
    tech_key = ",".join(sorted([t.strip().lower() for t in technologies]))
    area_key = ",".join(sorted([b.strip().lower() for b in businessareas]))
    return f"{tech_key}||{area_key}"

def kickoff_crew(input_id, technologies: list[str], businessareas: list[str]):
    try:
        company_research_crew = TechnologyResearchCrew(input_id)
        company_research_crew.setup_crew(technologies, businessareas)

        raw_results = company_research_crew.kickoff()

        # Normalize result
        result = raw_results
        if isinstance(raw_results, str):
            try:
                result = json.loads(raw_results)
            except Exception:
                result = {"businessareas": []}

        # ✅ Update state
        with outputs_lock:
            outputs[input_id].status = "COMPLETE"
            outputs[input_id].result = result
            outputs[input_id].events.append(
                Event(timestamp=datetime.now(), data="Crew complete")
            )

    except Exception as e:
        with outputs_lock:
            outputs[input_id].status = "ERROR"
            outputs[input_id].result = {"error": str(e)}
            outputs[input_id].events.append(
                Event(timestamp=datetime.now(), data="Crew failed")
            )

@app.route('/api/multiagent', methods=['POST'])
def run_crew():
    data = request.json
    if not data or 'technologies' not in data or 'businessareas' not in data:
        abort(400, description="Invalid request with missing data.")

    input_id = str(uuid4())
    technologies = data['technologies']
    businessareas = data['businessareas']

    # ✅ Initialize state BEFORE starting thread
    with outputs_lock:
        outputs[input_id] = type("Output", (), {})()
        outputs[input_id].status = "STARTED"
        outputs[input_id].result = None
        outputs[input_id].events = []

    thread = Thread(target=kickoff_crew, args=(input_id, technologies, businessareas), daemon=True)
    thread.start()

    return jsonify({"input_id": input_id}), 200


@app.route('/api/multiagent/<input_id>', methods=['GET'])
def get_status(input_id):
    with outputs_lock:
        output = outputs.get(input_id)

    if output is None:
        return jsonify({
            "input_id": input_id,
            "status": "STARTING",
            "result": None,
            "events": []
        }), 200

    return jsonify({
        "input_id": input_id,
        "status": output.status,
        "result": output.result,
        "events": [
            {"timestamp": e.timestamp.isoformat(), "data": e.data}
            for e in getattr(output, "events", [])
        ]
    })

@app.route('/api/db-chat', methods=['POST'])
def db_chat():
    data = request.json
    if not data or 'question' not in data:
        abort(400, description="Missing question")

    question = data['question']
    result = ask_db(question)

    return jsonify(result)


@app.route('/api/db-write', methods=['POST'])
def db_write():
    data = request.json
    if not data or 'question' not in data:
        abort(400, description="Missing question")

    question = data['question']
    result = ask_db(question, allow_write=True)

    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True, port=3001)
