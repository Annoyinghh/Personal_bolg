import hashlib
import random
from typing import List, Dict
import httpx
from ..config import settings

BAIDU_TRANSLATE_URL = "https://fanyi-api.baidu.com/api/trans/vip/translate"

async def translate_text(text: str, from_lang: str = "auto", to_lang: str = "zh") -> str:
    """翻译单个文本"""
    if not text.strip():
        return ""
    
    # 如果已经是中文，直接返回
    if all('\u4e00' <= char <= '\u9fff' for char in text.replace(" ", "")):
        return text
    
    salt = random.randint(32768, 65536)
    sign_str = settings.BAIDU_APP_ID + text + str(salt) + settings.BAIDU_SECRET_KEY
    sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    
    params = {
        "q": text,
        "from": from_lang,
        "to": to_lang,
        "appid": settings.BAIDU_APP_ID,
        "salt": salt,
        "sign": sign
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(BAIDU_TRANSLATE_URL, params=params, timeout=10.0)
            data = response.json()
            
            if "trans_result" in data:
                return data["trans_result"][0]["dst"]
            return text
    except Exception as e:
        print(f"翻译错误: {e}")
        return text

async def batch_translate(texts: List[str], from_lang: str = "auto", to_lang: str = "zh") -> List[Dict[str, str]]:
    """批量翻译"""
    results = []
    for text in texts:
        translation = await translate_text(text, from_lang, to_lang)
        results.append({
            "original": text,
            "translation": translation
        })
    return results
