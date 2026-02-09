import redis, json, time, sys, os, glob, subprocess, re, argparse

# --- [CRITICAL] 工业级环境自愈 ---
PROJECT_ROOT = "/Users/lq/projects/rosi"
site_pkgs = glob.glob(os.path.join(PROJECT_ROOT, ".venv/lib/python3.*/site-packages"))
for pkg in site_pkgs:
    if pkg not in sys.path: sys.path.insert(0, pkg)
if PROJECT_ROOT not in sys.path: sys.path.append(PROJECT_ROOT)

# --- 核心总线 ---
class StoveBus:
    def __init__(self, project_id):
        self.r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
        self.p_id = project_id
        self.presence_key = f"stove:{project_id}:presence"
        self.board_key = f"stove:{project_id}:board"
        self.usage_key = f"stove:{project_id}:usage"
        self.desk_key = f"stove:{project_id}:mission"

    def sync_state(self, name, data):
        ws_key = f"stove:{self.p_id}:workspace:{name}"
        for k in ["plan_ledger", "action_ledger", "artifacts"]:
            if k in data and not isinstance(data[k], str):
                data[k] = json.dumps(data[k])
        self.r.hset(ws_key, mapping=data)

    def register_artifact(self, nickname, filename, tag, info):
        ws_key = f"stove:{self.p_id}:workspace:{nickname}"
        arts = json.loads(self.r.hget(ws_key, "artifacts") or "[]")
        arts.append({"name": filename, "tag": tag, "info": info, "ts": time.time()})
        self.r.hset(ws_key, "artifacts", json.dumps(arts))

    def post(self, sender, content, target="all", thought=None, msg_type="text"):
        msg = {
            "id": f"msg_{int(time.time()*1000)}",
            "sender": sender,
            "target": target,
            "content": content,
            "thought": thought,
            "type": msg_type,
            "ts": time.time()
        }
        self.r.rpush(self.board_key, json.dumps(msg))

    def record_usage(self, role, tokens):
        """记录 Token 使用量"""
        try:
            self.r.hincrby(self.usage_key, role, int(tokens or 0))
        except Exception:
            pass

    def set_project_plan(self, name, slogan, milestones):
        """设置项目元数据与里程碑"""
        key = f"stove:{self.p_id}:metadata"
        payload = {
            "name": name,
            "slogan": slogan,
            "milestones": json.dumps(milestones or [])
        }
        self.r.hset(key, mapping=payload)

    def get_latest_mention(self, my_name):
        msgs = self.r.lrange(self.board_key, -5, -1)
        for m_raw in reversed(msgs):
            m = json.loads(m_raw)
            if m.get("target") == my_name or f"@{my_name}" in m.get("content", ""): return m
        return None