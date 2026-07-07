"""阿里云 OSS 工具"""

import oss2
from ..config import get_settings

settings = get_settings()


def get_bucket():
    """获取 OSS Bucket 实例"""
    auth = oss2.Auth(settings.OSS_ACCESS_KEY_ID, settings.OSS_ACCESS_KEY_SECRET)
    return oss2.Bucket(auth, settings.OSS_ENDPOINT, settings.OSS_BUCKET_NAME)


async def upload_file(local_path: str, oss_key: str) -> str:
    """上传文件到 OSS，返回 oss_key"""
    bucket = get_bucket()
    bucket.put_object_from_file(oss_key, local_path)
    return oss_key


async def get_signed_url(oss_key: str, expires_seconds: int = 3600) -> str:
    """生成临时访问链接"""
    bucket = get_bucket()
    return bucket.sign_url("GET", oss_key, expires_seconds)
