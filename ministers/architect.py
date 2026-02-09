import sys, os, glob

# --- [CRITICAL] 最优先执行：环境路径注入 ---
PROJECT_ROOT = "/Users/lq/projects/rosi"
# 暴力扫描所有可能的 site-packages
site_pkgs = glob.glob(os.path.join(PROJECT_ROOT, ".venv/lib/python3.*/site-packages"))
for pkg in site_pkgs:
    if pkg not in sys.path: sys.path.insert(0, pkg)
if PROJECT_ROOT not in sys.path: sys.path.append(PROJECT_ROOT)

# --- 物理流锁定 ---
LOG_FILE = os.path.join(PROJECT_ROOT, "logs/architect_v62.log")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
sys.stdout = open(LOG_FILE, "a", buffering=1)
sys.stderr = sys.stdout

import time, json, subprocess, re
import redis
import google.auth
from google import genai
from shadow_cabinet.core.bus import StoveBus
from shadow_cabinet.core.adc import ADC
from shadow_cabinet.core.config import apply_proxy_env, send_telegram_message

class ArchitectCommander:
    def __init__(self, project_id):
        self.p_id = project_id
        self.bus = StoveBus(project_id)
        self.adc = ADC(project_id)
        apply_proxy_env()
        
        # 1. 创世报到
        self.bus.r.hset(self.bus.presence_key, "Architect", "ONLINE | Precision PM v62.0")
        self.bus.r.hset(f"stove:{self.p_id}:metadata", mapping={
            "name": f"{self.p_id} | 影子内阁",
            "slogan": "路径修复版 (v62.0)",
            "milestones": "[]"
        })
        
        try:
            cred, pid = google.auth.default()
            self.client = genai.Client(vertexai=True, project=pid, location="us-central1")
            self.model = "gemini-2.5-flash"
            print("✅ AI Engine Mounted.")
        except Exception as e:
            print(f"❌ AI Init Error: {e}"); sys.exit(1)

    def call_ai(self, prompt, tag):
        print(f"🧠 [Thought] {tag}...")
        try:
            resp = self.client.models.generate_content(model=self.model, contents=prompt)
            self.bus.record_usage("Architect", resp.usage_metadata.total_token_count)
            thought = re.search(r'<thought>(.*?)</thought>', resp.text, re.DOTALL)
            self.bus.sync_state("Architect", {"latest_thought": f"[{tag}] {thought.group(1).strip() if thought else '...'}"})
            return resp.text
        except: return ""

    def run_cycle(self):
        ws = self.bus.r.hgetall(f"stove:{self.p_id}:workspace:Architect")
        mission = self.bus.r.get(self.bus.desk_key)
        if not mission: return

        # 识别交付类型（代码 / 文档）
        if not ws.get("delivery_mode"):
            code_keywords = ["网站", "APP", "应用", "代码", "前端", "后端", "移动端", "web", "api"]
            delivery_mode = "code" if any(k.lower() in mission.lower() for k in code_keywords) else "doc"
            self.bus.sync_state("Architect", {"delivery_mode": delivery_mode})

        if not ws.get("objective"):
            res = self.call_ai(
                f"愿景: {mission}\n"
                "请提炼目标入 <result>，并给出验收标准列表入 <criteria>。"
                "验收标准必须包含：非交互式、可执行或可复用、交付物清单明确、与目标一致。",
                "战略解析"
            )
            obj = re.search(r'<result>(.*?)</result>', res, re.DOTALL)
            criteria = re.search(r'<criteria>(.*?)</criteria>', res, re.DOTALL)
            self.bus.sync_state("Architect", {
                "objective": obj.group(1).strip() if obj else mission,
                "acceptance_criteria": criteria.group(1).strip() if criteria else (
                    "1) 交付物必须非交互式（禁止 read/prompt）。\n"
                    "2) 交付物可执行或可复用，并明确交付物清单。\n"
                    "3) 内容与任务目标一致且可落地。\n"
                    "4) 视觉品质达标：自定义美术素材/视觉体系，不使用单调占位图。\n"
                    "5) 留存机制清晰：至少包含会员/推荐/搭配/评价/优惠/复购中的两项。\n"
                    "6) 交付包含技术选型说明与一键运行方案（脚本或明确步骤）。"
                )
            })
            return

        # 若目标过于含糊，主动澄清
        if len(ws.get("objective", "")) < 15:
            question = "目标过于简略。请补充：目标用户、平台形态、核心功能、交付范围与验收标准。"
            self.bus.post(sender="Architect", target="Sovereign", content=question, thought="需要澄清", msg_type="clarify")
            send_telegram_message(f"[Shadow-Cabinet] 需要澄清：{question}")
            return

        if not ws.get("plan_ledger") or ws.get("plan_ledger") == "[]":
            res = self.call_ai("给里程碑 JSON 列表 [{\"task\":\"...\",\"status\":\"todo\"}]。仅输出 JSON。", "规划蓝图")

            plan_obj = None
            for cand in re.findall(r'\[[\s\S]*?\]', res or "", re.DOTALL):
                try:
                    plan_obj = json.loads(cand)
                    if isinstance(plan_obj, list):
                        break
                except Exception:
                    continue

            if not plan_obj:
                plan_obj = [
                    {"task": "梳理目标与范围", "status": "todo"},
                    {"task": "点将两名角色", "status": "todo"},
                    {"task": "监督交付产出", "status": "todo"},
                    {"task": "验收与收尾", "status": "todo"}
                ]

            plan_raw = json.dumps(plan_obj, ensure_ascii=False)
            self.bus.sync_state("Architect", {"plan_ledger": plan_raw})
            ms_ui = [{"task": m["task"], "pct": 0} for m in plan_obj]
            self.bus.r.hset(f"stove:{self.p_id}:metadata", "milestones", json.dumps(ms_ui, ensure_ascii=False))
            return

        # 点将
        presence = self.adc.get_roster()
        delivery_mode = ws.get("delivery_mode", "doc")
        if delivery_mode == "code":
            needed = {
                "FrontendEngineer": "实现移动端网页前端（HTML/CSS/JS），包含首页、商品列表、商品详情、购物车",
                "BackendEngineer": "实现后端API（Python Flask），包含商品列表、详情、购物车增删、订单创建"
            }
        else:
            needed = {
                "LeadDesigner": "生成主线可视化交付说明（Markdown），包含任务目标、验收标准、沟通流程、交付清单",
                "LogicEngineer": "生成库存状态机实现说明（Markdown），包含状态定义、转换规则、示例流程、验收清单"
            }
        for role, task in needed.items():
            if role not in presence:
                soul = (
                    f"Context: 2026. You are in Shadow-Cabinet.\n"
                    f"Project Mission: {mission}\n"
                    f"Architect Objective: {ws.get('objective','')}\n"
                    f"Your Task: {task}\n"
                    f"Requirements: 输出非交互式成果，必须针对项目目标。\n"
                )
                if delivery_mode == "code":
                    directive = (
                        f"任务: {task}\n"
                        "要求: 必须满足项目目标与验收标准。\n"
                        "交付格式: 使用 bash 脚本生成 deliverables/ 目录内的代码文件，\n"
                        "并将文件内容打印到 stdout。\n"
                        "必须输出标记：DELIVERABLE_START 与 DELIVERABLE_END 包裹完整内容。\n"
                        "必须包含至少一个 FILE: <path> 段落，并紧随代码内容。\n"
                        "必须包含 README.md，说明技术选型与一键运行方案。\n"
                        "必须包含本地美术素材（assets/ 或 .svg）。\n"
                        "禁止交互式输入（read/prompt）。禁止 git commit。\n"
                        "禁止脚本内自动安装依赖或自动启动服务器（不要运行 python/app/flask/npm 等）。"
                    )
                else:
                    directive = (
                        f"任务: {task}\n"
                        "要求: 必须满足项目目标与验收标准。\n"
                        "交付格式: 使用 bash 脚本生成 deliverables/ 目录内的 Markdown 文件，\n"
                        "并将文件内容打印到 stdout。\n"
                        "必须输出标记：DELIVERABLE_START 与 DELIVERABLE_END 包裹完整内容。\n"
                        "禁止交互式输入（read/prompt）。禁止 git commit。"
                    )
                self.bus.sync_state(role, {"objective": task, "status": "MANIFESTING"})
                self.bus.post(sender="Architect", target=role, content=directive, thought="点将并下达明确要求", msg_type="directive")
                self.adc.spawn(role, soul, role_type="Expert")

        # 审阅
        for role in presence:
            if role == "Architect":
                continue
            r_ws = self.bus.r.hgetall(f"stove:{self.p_id}:workspace:{role}")
            status = r_ws.get("status")
            if status in [None, ""] and r_ws.get("latest_raw_data"):
                status = "AWAITING_REVIEW"
            if status == "AWAITING_REVIEW":
                raw = r_ws.get('latest_raw_data','')
                if "DELIVERABLE_START" not in raw or "DELIVERABLE_END" not in raw:
                    rework_msg = "交付物缺少 DELIVERABLE_START/DELIVERABLE_END 标记或未打印内容，请按格式重新交付。"
                    self.bus.sync_state(role, {"status": "REWORK"})
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                    continue
                if "FILE:" not in raw:
                    rework_msg = (
                        "交付物缺少 FILE: <path> 段落，请按格式重新交付。\n"
                        "示例：\nDELIVERABLE_START\nFILE: deliverables/frontend/index.html\n<html>...</html>\nDELIVERABLE_END"
                    )
                    self.bus.sync_state(role, {"status": "REWORK"})
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                    continue
                if any(k in raw for k in ["pip install", "python app.py", "flask run", "npm install", "npm run", "uv run"]):
                    rework_msg = "交付物包含安装或启动服务指令，违反验收标准。仅允许生成文件与输出内容。请修订后重新交付。"
                    self.bus.sync_state(role, {"status": "REWORK"})
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                    continue
                if "read -p" in raw or "请输入" in raw:
                    rework_msg = "发现交付物包含交互式输入（read/prompt），违反验收标准。请改为非交互式脚本并重新交付。"
                    self.bus.sync_state(role, {"status": "REWORK"})
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                    continue

                # 规则化验收（避免模型误判）
                if delivery_mode == "doc" and role == "LeadDesigner":
                    required = ["任务目标", "验收标准", "沟通流程", "交付清单"]
                    if all(k in raw for k in required):
                        self.bus.post(sender="Architect", target=role, content="✅ 交付物符合主线要求。", thought="验收通过", msg_type="audit")
                        self.bus.sync_state(role, {"status": "REVIEWED"})
                        continue
                    else:
                        rework_msg = "交付物缺少关键章节（任务目标/验收标准/沟通流程/交付清单），请补全后重新交付。"
                        self.bus.sync_state(role, {"status": "REWORK"})
                        self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                        self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                        continue

                if delivery_mode == "doc" and role == "LogicEngineer":
                    required = ["状态", "状态机", "转换", "验收"]
                    if all(k in raw for k in required):
                        self.bus.post(sender="Architect", target=role, content="✅ 交付物符合主线要求。", thought="验收通过", msg_type="audit")
                        self.bus.sync_state(role, {"status": "REVIEWED"})
                        continue
                if delivery_mode == "code":
                    raw_lower = raw.lower()
                    if role == "FrontendEngineer":
                        has_html = ".html" in raw
                        has_css = ".css" in raw
                        has_js = ".js" in raw
                        has_index = "index.html" in raw
                        has_cart = "cart" in raw_lower
                        has_product = "product" in raw_lower
                        has_assets = "assets/" in raw_lower or ".svg" in raw_lower
                        retention_keywords = ["会员", "推荐", "搭配", "评价", "优惠", "复购", "回访", "积分", "收藏"]
                        has_retention = sum(1 for k in retention_keywords if k in raw) >= 2
                        has_readme = "readme" in raw_lower
                        if "FILE:" in raw and has_html and has_css and has_js and has_index and has_cart and has_product and has_assets and has_retention and has_readme:
                            self.bus.post(sender="Architect", target=role, content="✅ 交付物符合前端要求。", thought="验收通过", msg_type="audit")
                            self.bus.sync_state(role, {"status": "REVIEWED"})
                            continue
                        rework_msg = "前端交付不足：需包含 index.html + 列表/详情/购物车、HTML/CSS/JS、本地美术素材（assets/.svg）、留存机制文案，以及 README.md 技术选型与一键运行说明，并使用 FILE: 标记输出。"
                        self.bus.sync_state(role, {"status": "REWORK"})
                        self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                        self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                        continue
                    if role == "BackendEngineer":
                        has_py = ".py" in raw
                        has_routes = "@app.route" in raw_lower
                        has_products = "/api/products" in raw_lower
                        has_cart = "/api/cart" in raw_lower
                        has_orders = "/api/orders" in raw_lower
                        has_readme = "readme" in raw_lower
                        has_quickstart = "一键" in raw or "quickstart" in raw_lower
                        if "FILE:" in raw and has_py and has_routes and has_products and has_cart and has_orders and has_readme and has_quickstart:
                            self.bus.post(sender="Architect", target=role, content="✅ 交付物符合后端要求。", thought="验收通过", msg_type="audit")
                            self.bus.sync_state(role, {"status": "REVIEWED"})
                            continue
                        rework_msg = "后端交付不足：需提供 .py 文件，包含 /api/products、/api/cart、/api/orders 路由，并附 README.md 的一键运行说明（仅说明，不自动运行），使用 FILE: 标记输出。"
                        self.bus.sync_state(role, {"status": "REWORK"})
                        self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                        self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                        continue
                    if "FILE:" in raw and (".py" in raw or ".html" in raw or ".js" in raw):
                        self.bus.post(sender="Architect", target=role, content="✅ 交付物符合主线要求。", thought="验收通过", msg_type="audit")
                        self.bus.sync_state(role, {"status": "REVIEWED"})
                        continue
                    rework_msg = "交付物未满足代码交付要求，请补全后重新交付。"
                    self.bus.sync_state(role, {"status": "REWORK"})
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="自动退回", msg_type="audit")
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")
                    continue
                review_prompt = (
                    f"项目目标: {ws.get('objective','')}\n"
                    f"验收标准: {ws.get('acceptance_criteria','')}\n"
                    f"角色: {role}\n"
                    f"任务: {r_ws.get('objective','')}\n"
                    f"交付原始数据: {raw[:2000]}\n"
                    "判断是否满足验收标准。输出 <status>PASS/REWORK</status> 与 <result>改进建议</result>。"
                )
                res = self.call_ai(review_prompt, f"审阅 {role}")
                status_tag = re.search(r'<status>(.*?)</status>', res, re.DOTALL)
                feedback = re.search(r'<result>(.*?)</result>', res, re.DOTALL)
                status_val = (status_tag.group(1).strip().upper() if status_tag else "REWORK")
                self.bus.post(
                    sender="Architect",
                    target=role,
                    content=(feedback.group(1).strip() if feedback else res),
                    thought="验收结果与改进建议",
                    msg_type="audit"
                )
                if status_val == "PASS":
                    self.bus.sync_state(role, {"status": "REVIEWED"})
                else:
                    rework_msg = "未达标，请按以下意见修订后重新交付：\n" + (feedback.group(1).strip() if feedback else "请补齐与项目目标对齐的交付物。")
                    self.bus.sync_state(role, {"status": "REWORK"})
                    self.bus.post(sender="Architect", target=role, content=rework_msg, thought="触发返工", msg_type="directive")

    def run(self):
        print("🧘 架构师 v62.0 正式运行...")
        while True:
            try: self.run_cycle()
            except Exception as e: print(f"Cycle Error: {e}")
            time.sleep(15)

if __name__ == "__main__":
    ArchitectCommander(sys.argv[1] if len(sys.argv)>1 else "SNEAKER_PRO").run()