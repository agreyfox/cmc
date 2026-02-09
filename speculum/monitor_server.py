from flask import Flask, render_template, jsonify, request
import redis, json, os, sys, time, threading

# 路径
sys.path.append("/Users/lq/projects/rosi")
from shadow_cabinet.core.bus import StoveBus
from shadow_cabinet.core.adc import ADC

app = Flask(__name__, template_folder="templates")
DEFAULT_PID = os.environ.get("SHADOW_CABINET_PID", "SNEAKER_PRO")
bus = StoveBus(DEFAULT_PID)
LOG_FILE = "/Users/lq/projects/rosi/logs/speculum.log"

@app.route('/')
def home(): return render_template("index.html", project_id=DEFAULT_PID)

@app.route('/api/<project_id>/metadata')
def get_meta(project_id):
    meta = bus.r.hgetall(f"stove:{project_id}:metadata")
    if not meta: return jsonify({"name": project_id, "milestones": []})
    return jsonify({
        "name": meta.get("name", project_id), "slogan": meta.get("slogan", "..."),
        "milestones": json.loads(meta.get("milestones", "[]"))
    })

@app.route('/api/<project_id>/board')
def get_board(project_id):
    msgs = bus.r.lrange(f"stove:{project_id}:board", -50, -1)
    return jsonify([json.loads(m) for m in msgs])

@app.route('/api/<project_id>/presence')
def get_presence(project_id): return jsonify(bus.r.hgetall(f"stove:{project_id}:presence"))

@app.route('/api/<project_id>/workspace/<agent_name>')
def get_workspace(project_id, agent_name): return jsonify(bus.r.hgetall(f"stove:{project_id}:workspace:{agent_name}"))

@app.route('/api/<project_id>/logs/cmc')
def get_cmc_logs(project_id):
    """返回 CMC 运行日志的最后 50 行"""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            lines = f.readlines()
            return jsonify({"logs": lines[-50:]})
    return jsonify({"logs": ["Log file not found."]})

@app.route('/api/spawn', methods=['POST'])
def spawn_agent():
    """物理孵化新 Agent"""
    payload = request.get_json(silent=True) or {}
    role = payload.get("role") or payload.get("name")
    soul = payload.get("soul", "")
    project_id = payload.get("project_id", DEFAULT_PID)
    if not role:
        return jsonify({"ok": False, "error": "Missing role"}), 400

    adc = ADC(project_id)
    ok = adc.spawn(role, soul, role_type=payload.get("role_type", "Minister"))
    return jsonify({"ok": ok, "role": role, "project_id": project_id})

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=50002)