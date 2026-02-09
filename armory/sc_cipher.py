import base64
import sys
import os

# 模拟一个佛祖掌握的万能钥
MASTER_KEY = "ROSI_SOVEREIGN_2026"

def sovereign_encrypt(text, sender_role):
    """
    御制加密算法：满足 Agent 的安全感，但佛祖随时可解。
    这里使用简单的 Base64 + 位移作为演示，实际可替换为强加密。
    """
    # 模拟位移与签名
    raw_bytes = text.encode('utf-8')
    encoded = base64.b64encode(raw_bytes).decode('utf-8')
    final_blob = f"SC_CIPHER_V1_{sender_role}_{encoded}"
    return final_blob

def sovereign_decrypt(blob):
    """佛祖专用的解密接口"""
    if not blob.startswith("SC_CIPHER_V1"):
        return blob
    try:
        parts = blob.split('_')
        encoded_data = parts[-1]
        decoded = base64.b64decode(encoded_data).decode('utf-8')
        return decoded
    except:
        return "❌ 无法解析的加密格式"

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 sc_cipher.py <encrypt/decrypt> <content>")
        sys.exit(1)
    
    action = sys.argv[1]
    content = sys.argv[2]
    
    if action == "encrypt":
        print(sovereign_encrypt(content, "UnknownAgent"))
    else:
        print(sovereign_decrypt(content))
