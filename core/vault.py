import redis, json, time, sys, os

# 环境路径
sys.path.append("/Users/lq/projects/rosi")
try:
    import config
except ImportError:
    class Dummy: REDIS_HOST='localhost'; REDIS_PORT=6379
    config = Dummy()

class CabinetVault:
    """
    影子内阁藏经阁：负责 Agent 文档的标准化存储与检索
    命名规范: stove:{project_id}:vault:{role}:{type}:{name}
    """
    def __init__(self, project_id="ROSI_MAIN"):
        self.r = redis.Redis(host=config.REDIS_HOST, port=config.REDIS_PORT, decode_responses=True)
        self.p_id = project_id

    def save_doc(self, role, doc_type, name, content, tags=None):
        """
        保存文档
        doc_type: draft (草稿), artifact (原始数据), report (报告)
        """
        key = f"stove:{self.p_id}:vault:{role}:{doc_type}:{name}"
        payload = {
            "meta": {
                "owner": role,
                "type": doc_type,
                "name": name,
                "ts": time.time(),
                "tags": tags or []
            },
            "content": content
        }
        self.r.set(key, json.dumps(payload))
        print(f"📁 [Vault] 文档已归档: {key}")
        return key

    def get_doc(self, role, doc_type, name):
        """读取文档"""
        key = f"stove:{self.p_id}:vault:{role}:{doc_type}:{name}"
        raw = self.r.get(key)
        return json.loads(raw) if raw else None

    def list_all_docs(self, role="*"):
        """搜索文档列表"""
        pattern = f"stove:{self.p_id}:vault:{role}:*"
        return self.r.keys(pattern)

if __name__ == "__main__":
    # 演示：架构师存入一份项目章程
    vault = CabinetVault("ROSI_MAIN")
    vault.save_doc("Architect", "report", "Project_Charter", "这是项目的最高纲领...", tags=["core", "init"])
    print("✅ 藏经阁初始化演示成功。")
