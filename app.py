import json
import os
from flask import Flask, render_template, request, redirect, url_for, send_file

app = Flask(__name__)
DATA_FILE = "triggers.json"

def load_triggers():
    """Safely parses the production triggers JSON config dataset."""
    if not os.path.exists(DATA_FILE) or os.stat(DATA_FILE).st_size == 0:
        return {"hardcoded_triggers": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {"hardcoded_triggers": []}

def save_triggers(data):
    """Writes the updated configuration dictionaries cleanly back to disk."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

@app.route("/")
def index():
    """Root redirect route directly forwarding to the dashboard management portal."""
    return redirect(url_for("admin_dashboard"))

@app.route("/admin", methods=["GET"])
def admin_dashboard():
    """Renders the administrative view displaying active rule states."""
    data = load_triggers()
    return render_template("admin.html", triggers=data.get("hardcoded_triggers", []))

@app.route("/admin/add", methods=["POST"])
def add_trigger():
    """Extracts UI form parameters and merges them into the system schema data configurations."""
    rule_id = request.form.get("rule_id", "").strip().lower()
    raw_keywords = request.form.get("keywords", "").strip()
    response_text = request.form.get("response", "").strip()

    if not rule_id or not raw_keywords or not response_text:
        return redirect(url_for("admin_dashboard"))

    # Convert comma-separated structural sequences into low-level array values
    keywords_list = [kw.strip().lower() for kw in raw_keywords.split(",") if kw.strip()]

    data = load_triggers()
    
    # Check if identity handle is unique, otherwise drop older index mapping states
    updated = False
    for idx, trigger in enumerate(data["hardcoded_triggers"]):
        if trigger["id"] == rule_id:
            data["hardcoded_triggers"][idx] = {
                "id": rule_id,
                "keywords": keywords_list,
                "response": response_text
            }
            updated = True
            break

    if not updated:
        new_trigger = {
            "id": rule_id,
            "keywords": keywords_list,
            "response": response_text
        }
        data["hardcoded_triggers"].append(new_trigger)
    
    save_triggers(data)
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/delete/<string:rule_id>", methods=["POST"])
def delete_trigger(rule_id):
    """Filters target execution parameters out of running operational configurations."""
    data = load_triggers()
    data["hardcoded_triggers"] = [t for t in data["hardcoded_triggers"] if t["id"] != rule_id]
    save_triggers(data)
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/download-json", methods=["GET"])
def download_json():
    """Stream attachment route allowing developers to pull updated file properties before container wipeouts."""
    try:
        if not os.path.exists(DATA_FILE):
            save_triggers({"hardcoded_triggers": []})
        return send_file(
            DATA_FILE,
            mimetype="application/json",
            as_attachment=True,
            download_name="triggers.json"
        )
    except Exception:
        return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)