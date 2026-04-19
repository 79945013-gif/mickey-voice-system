"""
豆包TTS语音合成模块
"""
import json
import requests
import base64
import io
from typing import Optional, Union
from pydub import AudioSegment
from pydub.playback import play
import tempfile
import os

from config import config


class DoubaoTTS:
    """豆包TTS客户端"""
    
    def __init__(self):
        self.appid = config.doubao.tts_appid
        self.token = config.doubao.tts_token
        self.cluster = config.doubao.tts_cluster
        self.base_url = config.doubao.tts_base_url
        
        # 默认音频参数
        self.voice_type = config.audio.tts_voice_type
        self.speed_ratio = config.audio.tts_speed_ratio
        self.loudness_ratio = config.audio.tts_loudness_ratio
        self.explicit_language = config.audio.tts_explicit_language
    
    def synthesize(
        self,
        text: str,
        voice_type: Optional[str] = None,
        speed: Optional[float] = None,
        save_path: Optional[str] = None
    ) -> Optional[bytes]:
        """
        合成语音
        
        Args:
            text: 要合成的文本
            voice_type: 音色类型，默认使用配置中的音色
            speed: 语速，默认使用配置中的语速
            save_path: 保存路径，如果不指定则返回音频数据
            
        Returns:
            音频数据(bytes)或None
        """
        if not all([self.appid, self.token, self.cluster]):
            print("❌ TTS配置不完整，请先设置appid、token和cluster")
            return None
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer;{self.token}",
        }
        
        payload = {
            "app": {
                "appid": self.appid,
                "token": self.token,
                "cluster": self.cluster
            },
            "user": {
                "uid": "user_001"
            },
            "audio": {
                "voice_type": voice_type or self.voice_type,
                "encoding": "mp3",
                "speed_ratio": speed or self.speed_ratio,
                "volume_ratio": self.loudness_ratio,
                "pitch_ratio": 1.0,
                "explicit_language": self.explicit_language
            },
            "request": {
                "reqid": str(hash(text) % 1000000),
                "text": text,
                "operation": "query",
                "silence_duration": 0
            }
        }
        
        try:
            response = requests.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            
            if result.get("code") != 3000:
                print(f"❌ TTS合成失败: {result.get('message', '未知错误')}")
                return None
            
            # 解码音频数据
            audio_data = base64.b64decode(result["data"])
            
            # 保存到文件
            if save_path:
                with open(save_path, "wb") as f:
                    f.write(audio_data)
                print(f"✅ 音频已保存: {save_path}")
            
            return audio_data
            
        except requests.exceptions.RequestException as e:
            print(f"❌ TTS请求失败: {e}")
            return None
        except Exception as e:
            print(f"❌ TTS处理失败: {e}")
            return None
    
    def speak(
        self,
        text: str,
        voice_type: Optional[str] = None,
        speed: Optional[float] = None
    ) -> bool:
        """
        合成并播放语音
        
        Args:
            text: 要播放的文本
            voice_type: 音色类型
            speed: 语速
            
        Returns:
            是否成功
        """
        audio_data = self.synthesize(text, voice_type, speed)
        
        if not audio_data:
            return False
        
        try:
            # 使用pydub播放音频
            audio = AudioSegment.from_mp3(io.BytesIO(audio_data))
            play(audio)
            return True
        except Exception as e:
            print(f"❌ 播放失败: {e}")
            # 尝试保存到临时文件后用系统播放器播放
            try:
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                    tmp.write(audio_data)
                    tmp_path = tmp.name
                
                # 根据系统选择播放方式
                if os.name == 'posix':  # macOS/Linux
                    os.system(f"afplay {tmp_path} 2>/dev/null || mpg123 {tmp_path}")
                else:  # Windows
                    os.system(f"start {tmp_path}")
                
                # 清理临时文件
                os.unlink(tmp_path)
                return True
            except Exception as e2:
                print(f"❌ 备用播放也失败: {e2}")
                return False
    
    def get_available_voices(self) -> list:
        """
        获取可用音色列表
        火山引擎TTS音色列表，参考官方文档更新
        """
        voices = [
            # 通用中文音色
            {"id": "zh_female_qingxin", "name": "女声-清新", "language": "中文"},
            {"id": "zh_female_jixie", "name": "女声-机械", "language": "中文"},
            {"id": "zh_male_qingxin", "name": "男声-清新", "language": "中文"},
            {"id": "zh_male_jixie", "name": "男声-机械", "language": "中文"},
            # 情感音色
            {"id": "zh_female_wenrou", "name": "女声-温柔", "language": "中文"},
            {"id": "zh_male_chenwen", "name": "男声-沉稳", "language": "中文"},
            # 特色音色
            {"id": "zh_baby", "name": "童声-可爱", "language": "中文"},  # 适合小龙虾
            {"id": "zh_young", "name": "青年-活力", "language": "中文"},
            # 流式音色（如果支持）
            {"id": "BV001_streaming", "name": "女声-标准(流式)", "language": "中文"},
            {"id": "BV002_streaming", "name": "男声-标准(流式)", "language": "中文"},
        ]
        return voices


# 全局TTS实例
tts = DoubaoTTS()


if __name__ == "__main__":
    # 测试TTS
    print("🎵 豆包TTS测试")
    print("-" * 50)
    
    # 显示可用音色
    voices = tts.get_available_voices()
    print("\n可用音色:")
    for v in voices:
        print(f"  {v['id']}: {v['name']} ({v['language']})")
    
    # 测试合成
    test_text = "你好，我是豆包语音助手，很高兴为你服务！"
    print(f"\n测试文本: {test_text}")
    print("正在合成并播放...")
    
    success = tts.speak(test_text)
    if success:
        print("✅ 播放完成")
    else:
        print("❌ 播放失败")
