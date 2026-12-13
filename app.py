from flask import Flask, jsonify, render_template, request
from autocomplete_engine import AutocompleteEngine
from pathlib import Path

app = Flask(__name__)
DATA_FILE = Path(__file__).parent / "data" / "words.json"
engine = AutocompleteEngine.from_json(DATA_FILE)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/suggest")
def suggest():
    prefix = request.args.get("q", "").strip().lower()
    user_id = request.args.get("user_id", "guest").strip() or "guest"
    limit = min(max(request.args.get("limit", default=5, type=int), 1), 10)
    suggestions = engine.suggest(prefix, user_id=user_id, limit=limit)
    return jsonify({
        "query": prefix,
        "suggestions": suggestions,
        "history": engine.get_recent_searches(user_id),
        "algorithm": "Trie prefix lookup + max-heap ranking + user history hash map"
    })

@app.post("/api/search")
def record_search():
    body = request.get_json(silent=True) or {}
    user_id = str(body.get("user_id", "guest")).strip() or "guest"
    word = str(body.get("word", "")).strip().lower()
    if not word:
        return jsonify({"error": "Please enter a search term."}), 400
    engine.record_search(user_id, word)
    return jsonify({"ok": True, "history": engine.get_recent_searches(user_id)})

@app.get("/api/stats")
def stats():
    return jsonify(engine.stats())

if __name__ == "__main__":
    # Debug is convenient for a local college demo. Do not enable debug on a public server.
    app.run(host="127.0.0.1", port=5000, debug=True)
