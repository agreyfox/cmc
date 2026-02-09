import sys, os, glob, argparse

# --- [CRITICAL] 最优先执行：环境路径注入 ---
PROJECT_ROOT = "/Users/lq/projects/rosi"
site_pkgs = glob.glob(os.path.join(PROJECT_ROOT, ".venv/lib/python3.*/site-packages"))
for pkg in site_pkgs:
    if pkg not in sys.path: sys.path.insert(0, pkg)
if PROJECT_ROOT not in sys.path: sys.path.append(PROJECT_ROOT)

# 物理流接管
parser = argparse.ArgumentParser()
parser.add_argument("--name"); parser.add_argument("--project"); parser.add_argument("--soul")
args, unknown = parser.parse_known_args()

LOG_FILE = os.path.join(PROJECT_ROOT, f"logs/agent_{args.name}_v62.log")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
sys.stdout = open(LOG_FILE, "a", buffering=1)
sys.stderr = sys.stdout

import time, json, subprocess, re
import redis
import google.auth
from google import genai
from shadow_cabinet.core.bus import StoveBus
from shadow_cabinet.core.config import apply_proxy_env, HTTP_PROXY, HTTPS_PROXY, NO_PROXY

def agent_main(role, project, soul):
    bus = StoveBus(project)
    apply_proxy_env()
    try:
        cred, pid = google.auth.default()
        client = genai.Client(vertexai=True, project=pid, location="us-central1")
        print(f"✅ [{role}] AI Ready.")
    except Exception as e: print(f"❌ AI Error: {e}"); sys.exit(1)

    bus.r.hset(bus.presence_key, role, "ACTIVE | Ready")
    bus.post(sender=role, content=f"✅ {role} 已就位，等待指令。", msg_type="system")

    last_msg_id = None

    def extract_file_sections(text):
        sections = {}
        if not text:
            return sections
        text = text.replace("\r\n", "\n")
        matches = list(re.finditer(r"^FILE:\s*(.+)$", text, re.MULTILINE))
        for i, m in enumerate(matches):
            path = m.group(1).strip()
            start = m.end() + 1
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            content = text[start:end].replace("DELIVERABLE_END", "").strip("\n") + "\n"
            sections[path] = content
        return sections

    def write_deliverables(role, sections):
        if not sections:
            return []
        base_dir = os.path.join(PROJECT_ROOT, "shadow_cabinet", "deliverables", role)
        written = []
        for rel_path, content in sections.items():
            safe_path = rel_path.lstrip("/\\")
            out_path = os.path.join(base_dir, safe_path)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            try:
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(content)
                written.append(os.path.relpath(out_path, PROJECT_ROOT))
            except Exception:
                continue
        return written

    def execute_and_vault(text):
        bus.sync_state(role, {"status": "WORKING", "current_task": "物理攻坚中..."})
        bus.post(sender=role, content=f"🚀 开始执行任务：{text}", msg_type="report")
        try:
            resp = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=(
                    f"{soul}\n"
                    f"任务: {text}\n"
                    "要求: 输出 ```bash 块。脚本必须非交互式，禁止 read/prompt 等等待输入，"
                    "不得使用需要人工确认的步骤。"
                )
            )

            raw_out = ""
            resp_text = resp.text or ""
            if "DELIVERABLE_START" in resp_text and "FILE:" in resp_text:
                raw_out = resp_text
                cmds = []
            else:
                cmds = re.findall(r'```bash\n(.*?)\n```', resp_text, re.DOTALL)
                if not cmds:
                    if "FILE:" in resp_text or "DELIVERABLE_START" in resp_text:
                        raw_out = resp_text
                    else:
                        raise RuntimeError("模型未输出 bash 或可识别交付内容。")
                else:
                    for cmd in cmds:
                        forbidden = ["python app.py", "flask run", "npm install", "npm run", "uv run", "pip install"]
                        if any(x in cmd for x in forbidden):
                            raw_out += f"[SKIP] Detected forbidden command in script.\n"
                            continue
                        env = os.environ.copy()
                        env["http_proxy"] = HTTP_PROXY
                        env["https_proxy"] = HTTPS_PROXY
                        env["HTTP_PROXY"] = HTTP_PROXY
                        env["HTTPS_PROXY"] = HTTPS_PROXY
                        env["NO_PROXY"] = NO_PROXY
                        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, errors="replace", env=env, timeout=30)
                        raw_out += f"[{cmd}] -> {r.stdout}\n"

            # 聚合交付文件内容
            deliverable_sections = []
            search_roots = [
                os.path.join(os.getcwd(), "deliverables"),
                os.path.join(os.getcwd(), "frontend"),
                os.path.join(os.getcwd(), "backend"),
                os.path.join(os.getcwd(), "public"),
            ]
            ignore_dirs = {"venv", ".venv", "node_modules", "__pycache__", ".git", "dist", "build"}
            for root in search_roots:
                if not os.path.isdir(root):
                    continue
                for dirpath, dirnames, filenames in os.walk(root):
                    dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
                    for fname in filenames:
                        if not any(fname.endswith(ext) for ext in [".html", ".css", ".js", ".py", ".md", ".json", ".sh", ".svg"]):
                            continue
                        fpath = os.path.join(dirpath, fname)
                        rel_path = os.path.relpath(fpath, os.getcwd())
                        try:
                            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                                content = f.read()
                            deliverable_sections.append(f"FILE: {rel_path}\n{content}\n")
                        except Exception:
                            continue

            if deliverable_sections:
                raw_out += "\n".join(deliverable_sections)

            if "DELIVERABLE_START" not in raw_out:
                raw_out = f"DELIVERABLE_START\n{raw_out}\nDELIVERABLE_END"

            file_sections = extract_file_sections(raw_out)
            written_files = write_deliverables(role, file_sections)
            for fpath in written_files:
                bus.register_artifact(role, fpath, "deliverable", "Generated from FILE sections")

            bus.sync_state(role, {"latest_raw_data": raw_out})
            bus.register_artifact(role, "Work_Output.log", "report", f"Session: {int(time.time())}")
            bus.sync_state(role, {"status": "AWAITING_REVIEW", "current_task": "交付物已上架"})
            bus.post(sender=role, content=f"🚩 **交付**: {text[:30]} 已完成。", msg_type="report")
        except Exception as e:
            err_msg = f"{type(e).__name__}: {e}"
            bus.sync_state(role, {"status": "FAILED", "current_task": "执行失败", "latest_raw_data": err_msg})
            bus.post(sender=role, content=f"❌ 执行失败: {err_msg}", msg_type="alert")

    while True:
        ws = bus.r.hgetall(f"stove:{project}:workspace:{role}")
        mention = bus.get_latest_mention(role)
        if mention and mention.get("id") != last_msg_id:
            last_msg_id = mention.get("id")
            if mention.get("target") == role:
                if mention.get("type") == "directive":
                    content = mention.get("content", "")
                    bus.sync_state(role, {"objective": content, "status": "MANIFESTING"})
                    bus.post(sender=role, target=mention.get("sender", "all"), content=f"✅ 已接令: {content[:60]}...", msg_type="report")
                else:
                    bus.post(sender=role, target=mention.get("sender", "all"), content="已收到，开始处理。", msg_type="report")

        if ws.get("objective") and ws.get("status") in ["MANIFESTING", "REWORK"]:
            execute_and_vault(ws.get("objective"))
        time.sleep(10)

if __name__ == "__main__":
    agent_main(args.name, args.project, args.soul)
