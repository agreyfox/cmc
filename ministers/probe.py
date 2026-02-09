import os, time

TRACE_DIR = "/Users/lq/projects/rosi/logs/traces"
HEARTBEAT_FILE = os.path.join(TRACE_DIR, "architect.heartbeat")
STEP_FILE = os.path.join(TRACE_DIR, "architect.step")

def monitor():
    print("🛰️ [Probe] 物理痕迹监控哨所已启动...")
    while True:
        now = time.time()
        
        # 检查心跳
        if os.path.exists(HEARTBEAT_FILE):
            with open(HEARTBEAT_FILE, "r") as f:
                last_hb = float(f.read().strip())
            age = now - last_hb
            hb_status = "✅ ALIVE" if age < 30 else f"💀 DEAD (Silence for {int(age)}s)"
        else:
            hb_status = "❓ NO HEARTBEAT FILE"

        # 检查足迹
        if os.path.exists(STEP_FILE):
            with open(STEP_FILE, "r") as f:
                content = f.read().strip()
                ts, step = content.split("|")
            step_age = now - float(ts)
            step_info = f"Step: {step} ({int(step_age)}s ago)"
        else:
            step_info = "No steps recorded."

        print(f"[{time.ctime()}] Status: {hb_status} | {step_info}")
        time.sleep(5)

if __name__ == "__main__":
    monitor()
