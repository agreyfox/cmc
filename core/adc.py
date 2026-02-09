import os, subprocess, time, json, redis, sys

PROJECT_ROOT = "/Users/lq/projects/rosi"
UV_PATH = "/opt/homebrew/bin/uv"

class ADC:
    def __init__(self, project_id):
        self.p_id = project_id
        self.r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)

    def spawn(self, name, soul, role_type="Minister"):
        print(f"🧬 [ADC] 正在安全孵化: {name}...")
        
        # [CRITICAL FIX] 仅在档案袋缺失目标时才预置，不覆盖真圣旨
        ws_key = f"stove:{self.p_id}:workspace:{name}"
        if not self.r.hexists(ws_key, "objective"):
            self.r.hset(ws_key, mapping={
                "status": "MANIFESTING",
                "objective": "Waiting for Sovereign instruction...",
                "base_role": role_type
            })

        target_script = os.path.join(PROJECT_ROOT, f"shadow_cabinet/ministers/{'architect.py' if name == 'Architect' else 'agent_entry.py'}")
        
        cmd = f"nohup {UV_PATH} run --project {PROJECT_ROOT} --with google-genai --with google-auth --with redis python3 {target_script} --project {self.p_id} --name {name} --soul \"{soul}\" >> {PROJECT_ROOT}/logs/agent_{name}_phys.log 2>&1 &"
        
        try:
            subprocess.Popen(cmd, shell=True, cwd=PROJECT_ROOT, env=os.environ.copy())
            return True
        except Exception as e:
            print(f"❌ [ADC] 物理拉起失败: {e}")
            return False

    def get_roster(self): return self.r.hgetall(f"stove:{self.p_id}:presence")
