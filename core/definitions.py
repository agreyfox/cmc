"""
影子内阁：底层职能与权限规范
"""

BASE_ROLES = {
    "Architect": {
        "title": "中枢大脑",
        "power": ["决策", "招募", "验收"],
        "model": "gemini-2.5-flash"
    },
    "Striker": {
        "title": "先锋执行",
        "power": ["代码编写", "环境操作", "数据抓取"],
        "model": "gemini-2.5-flash"
    },
    "Auditor": {
        "title": "逻辑监察",
        "power": ["代码审查", "逻辑验证", "风险提示"],
        "model": "gemini-2.5-flash"
    },
    "Skeptic": {
        "title": "记录与防御",
        "power": ["文档维护", "历史记录", "反向思考"],
        "model": "gemini-1.5-flash"
    }
}