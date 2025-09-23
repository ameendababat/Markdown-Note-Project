from fastapi import Request, Response
import hashlib
import json


def generate_etag(data: dict) -> str:
    """Generate ETag from data"""
    content = json.dumps(data, sort_keys=True).encode('utf-8')
    return hashlib.md5(content).hexdigest()


def check_etag(request: Request, etag: str) -> bool:
    """Check if ETag matches If-None-Match header"""
    match = request.headers.get('if-none-match')
    return match and match == etag


def set_cache_headers(response: Response, etag: str, max_age: int = 300):
    """Set cache headers for response"""
    response.headers["ETag"] = etag
    response.headers["Cache-Control"] = f"max-age {max_age}"