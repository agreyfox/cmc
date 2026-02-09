import sys, os, time, redis, subprocess

# 环境准备
sys.path.append("/Users/lq/projects/rosi")
from shadow_cabinet.core.adc import ADC
from shadow_cabinet.core.bus import StoveBus

def sovereign_launch(project_id, mission):
    print(f"🏛️ [Sovereign] 影子内阁：开始‘握手协议’点火...")
    r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
    
    # 1. 清理旧 Presence，防止误判
    r.hdel(f"stove:{project_id}:presence", "Architect")
    r.set(f"stove:{project_id}:mission", mission)
    
    # 2. 调用 ADC 召唤统帅
    adc = ADC(project_id)
    print("📢 [Sovereign] 正在投射统帅 (Architect) 到物理层...")
    adc.spawn("Architect", "The Supreme Leader.", role_type="Commander")
    
    # 3. [HANDSHAKE] 同步守候
    print("⏳ [Sovereign] 正在等待统帅发回降落信号 (Handshake)...")
    start_time = time.time()
    while time.time() - start_time < 30: # 30秒超时
        presence = r.hgetall(f"stove:{project_id}:presence")
        if "Architect" in presence:
            print(f"✅ [Sovereign] 握手成功！统帅已在位 (Signal: {presence['Architect']})。")
            print(f"🚀 [Sovereign] 创世点火圆满成功。大屏监控已无缝对接。")
            return
        time.sleep(1)
    
    print("❌ [Sovereign] 统帅降落失败！超时未报到。")
    # 自动尸检：看一眼日志
    log_path = "/Users/lq/projects/rosi/logs/architect_v62.log"
    if os.path.exists(log_path):
        print("🔍 [Autopsy] 发现统帅日志碎片：")
        with open(log_path, "r") as f:
            print(f.readlines()[-5:])

def sovereign_whisper(project_id, message):
    r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
    r.set(f"stove:{project_id}:mission", message)
    bus = StoveBus(project_id)
    bus.post(sender="Sovereign", content=message, target="all", msg_type="directive")
    print("✅ [Sovereign] Whisper 已发布。")

def sovereign_status(project_id):
    r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
    presence = r.hgetall(f"stove:{project_id}:presence")
    print(f"📊 [Status] Project: {project_id}")
    print("👥 Presence:", presence or "(empty)")
    board = r.lrange(f"stove:{project_id}:board", -10, -1)
    print("🧾 Recent Board:")
    for m in board:
        print(m)

def sovereign_stop():
    patterns = ["monitor_server.py", "architect.py", "agent_entry.py"]
    for p in patterns:
        subprocess.run(["pkill", "-f", p], check=False)
    print("🛑 [Sovereign] 已尝试终止所有相关进程。")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 shadow_cabinet/cmc.py <start|whisper|status|stop> [args]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "start":
        p_id = sys.argv[2] if len(sys.argv) > 2 else "SNEAKER_PRO"
        mission_text = " ".join(sys.argv[3:]) or "启动 Sneaker Pro 开发。首要目标：交付一套能震撼潮流界的 UI 概念稿和完整的库存状态机逻辑。"
        sovereign_launch(p_id, mission_text)
    elif cmd == "whisper":
        if len(sys.argv) < 3:
            print("Usage: python3 shadow_cabinet/cmc.py whisper \"指令内容\" [project_id]")
            sys.exit(1)
        message = sys.argv[2]
        p_id = sys.argv[3] if len(sys.argv) > 3 else "SNEAKER_PRO"
        sovereign_whisper(p_id, message)
    elif cmd == "status":
        p_id = sys.argv[2] if len(sys.argv) > 2 else "SNEAKER_PRO"
        sovereign_status(p_id)
    elif cmd == "stop":
        sovereign_stop()
    else:
        print(f"Unknown command: {cmd}")
