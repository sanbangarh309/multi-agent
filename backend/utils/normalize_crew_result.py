import re
import json

def normalize_crew_result(raw_result):
    """
    Try to extract JSON from CrewAI output and normalize to:
    { "businessareas": [ ... ] }
    """
    if raw_result is None:
        return {"businessareas": []}

    # If it's already a dict with expected shape
    if isinstance(raw_result, dict) and "businessareas" in raw_result:
        return raw_result

    # If it's a list, wrap it
    if isinstance(raw_result, list):
        return {"businessareas": raw_result}

    # If it's a string, try to extract JSON block
    if isinstance(raw_result, str):
        # Try direct JSON parse
        try:
            parsed = json.loads(raw_result)
            if isinstance(parsed, dict) and "businessareas" in parsed:
                return parsed
            if isinstance(parsed, list):
                return {"businessareas": parsed}
        except Exception:
            pass

        # Try to extract JSON substring from text
        match = re.search(r"\{.*\}", raw_result, re.S)
        if match:
            try:
                parsed = json.loads(match.group(0))
                if isinstance(parsed, dict) and "businessareas" in parsed:
                    return parsed
            except Exception:
                pass

    # Fallback: empty result
    return {"businessareas": []}
