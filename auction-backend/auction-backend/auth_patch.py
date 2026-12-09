import sys
import hashlib
from passlib.context import CryptContext

# 备份原来的函数（如果需要的话）
_original_verify_password = None
_original_get_password_hash = None


def patch_auth():
    """
    修补认证函数，使其支持简单哈希
    """
    # 尝试导入原模块
    try:
        from app.utils import auth

        # 备份原始函数
        global _original_verify_password, _original_get_password_hash
        _original_verify_password = auth.verify_password
        _original_get_password_hash = auth.get_password_hash

        # 创建新的验证函数
        def patched_verify_password(plain_password: str, hashed_password: str) -> bool:
            """
            验证密码 - 支持 bcrypt 和简单哈希
            """
            # 首先尝试原函数（bcrypt）
            try:
                if _original_verify_password(plain_password, hashed_password):
                    return True
            except Exception:
                pass

            # 如果 bcrypt 失败，尝试简单哈希
            try:
                # 检查是否是简单哈希（64位十六进制）
                if len(hashed_password) == 64:
                    # 验证是否全部是十六进制字符
                    if all(c in "0123456789abcdefABCDEF" for c in hashed_password):
                        input_hash = hashlib.sha256(plain_password.encode()).hexdigest()
                        # 比较时都转为小写
                        return input_hash.lower() == hashed_password.lower()
            except Exception:
                pass

            return False

        def patched_get_password_hash(password: str) -> str:
            """生成密码哈希 - 仍然使用原函数"""
            return _original_get_password_hash(password)

        # 替换原模块中的函数
        auth.verify_password = patched_verify_password
        auth.get_password_hash = patched_get_password_hash

        print("✅ 认证补丁已应用：支持简单哈希密码")

    except Exception as e:
        print(f"❌ 应用认证补丁失败: {e}")


def unpatch_auth():
    """恢复原始函数"""
    try:
        from app.utils import auth

        if _original_verify_password:
            auth.verify_password = _original_verify_password
        if _original_get_password_hash:
            auth.get_password_hash = _original_get_password_hash

        print("✅ 认证补丁已移除")
    except Exception as e:
        print(f"❌ 移除补丁失败: {e}")