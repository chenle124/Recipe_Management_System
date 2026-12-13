from pwdlib import PasswordHash

import os
from datetime import datetime, timedelta, timezone

import jwt

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    return password_hasher.verify(password, stored_hash)


def create_access_token(user_id: int) -> str:
    secret_key = os.environ["JWT_SECRET_KEY"] #从环境变量读取签名密钥
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30) #用当前 UTC 时间加 30 分钟，算出令牌的过期时间

    payload = {"sub": str(user_id), "exp": expires_at} #定义令牌携带的数据。`sub` 是用户 ID，`exp` 是过期时间
    return jwt.encode(payload, secret_key, algorithm="HS256") #用密钥签名并返回令牌字符串


def read_access_token_user_id(token: str) -> int:
    claims = jwt.decode(
        token,
        os.environ["JWT_SECRET_KEY"],
        algorithms=["HS256"],
        options={"require": ["sub", "exp"]},
    )
    return int(claims["sub"])