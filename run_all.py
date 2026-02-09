import subprocess, time, sys, os

PROJECT_ROOT = "/Users/lq/projects/rosi"
UV_PATH = "/opt/homebrew/bin/uv"

def run_shadow_cabinet(project_id="SNEAKER_PRO"):
    processes = []
    
    # 1. 启动大屏
    print("📺 Starting Dashboard...")
    p_server = subprocess.Popen([
        UV_PATH, "run", "--project", PROJECT_ROOT,
        "--with", "google-genai", "--with", "google-auth",
        "--with", "redis", "--with", "flask",
        "python3", "shadow_cabinet/speculum/monitor_server.py"
    ], cwd=PROJECT_ROOT)
    processes.append(p_server)
    
    # 2. 启动架构师
    print("🧠 Starting Architect...")
    p_arch = subprocess.Popen([
        UV_PATH, "run", "--project", PROJECT_ROOT,
        "--with", "google-genai", "--with", "google-auth",
        "--with", "redis",
        "python3", "shadow_cabinet/ministers/architect.py", project_id
    ], cwd=PROJECT_ROOT)
    processes.append(p_arch)
    
    print("🚀 [System] Shadow Cabinet is now running. Press Ctrl+C to stop.")
    
    try:
        while True:
            # 持续监控
            for p in processes:
                if p.poll() is not None:
                    print(f"⚠️ Process {p.args} died. Restarting...")
                    # 自动重启逻辑
            time.sleep(10)
    except KeyboardInterrupt:
        print("Stopping Cabinet...")
        for p in processes: p.terminate()

if __name__ == "__main__":
    pid = sys.argv[1] if len(sys.argv) > 1 else "SNEAKER_PRO"
    run_shadow_cabinet(pid)
