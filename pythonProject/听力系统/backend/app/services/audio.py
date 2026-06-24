import os
import uuid
from typing import Optional
from gtts import gTTS
from pydub import AudioSegment
import tempfile

from ..config import settings

def ensure_upload_dir():
    """确保上传目录存在"""
    audio_dir = os.path.join(settings.UPLOAD_DIR, "audio")
    if not os.path.exists(audio_dir):
        os.makedirs(audio_dir)
    return audio_dir

def generate_audio(text: str, lang: str = "en") -> str:
    """生成音频文件，返回文件路径"""
    audio_dir = ensure_upload_dir()
    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = os.path.join(audio_dir, filename)
    
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(filepath)
        return f"/uploads/audio/{filename}"
    except Exception as e:
        print(f"音频生成错误: {e}")
        return ""

def adjust_speed(audio_path: str, speed: float = 1.0) -> str:
    """调整音频速度"""
    if speed == 1.0:
        return audio_path
    
    try:
        full_path = os.path.join(settings.UPLOAD_DIR, audio_path.lstrip("/uploads/"))
        audio = AudioSegment.from_file(full_path)
        
        # 调整速度
        if speed != 1.0:
            # 改变采样率来调整速度
            new_sample_rate = int(audio.frame_rate * speed)
            audio = audio._spawn(audio.raw_data, overrides={
                "frame_rate": new_sample_rate
            }).set_frame_rate(audio.frame_rate)
        
        # 保存新文件
        audio_dir = ensure_upload_dir()
        filename = f"{uuid.uuid4().hex}_speed{speed}.mp3"
        new_path = os.path.join(audio_dir, filename)
        audio.export(new_path, format="mp3")
        
        return f"/uploads/audio/{filename}"
    except Exception as e:
        print(f"速度调整错误: {e}")
        return audio_path

def get_audio_duration(audio_path: str) -> float:
    """获取音频时长（秒）"""
    try:
        full_path = os.path.join(settings.UPLOAD_DIR, audio_path.lstrip("/uploads/"))
        audio = AudioSegment.from_file(full_path)
        return len(audio) / 1000.0
    except Exception as e:
        print(f"获取时长错误: {e}")
        return 0.0
