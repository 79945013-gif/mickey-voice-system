"""
火山引擎 TTS 语音合成模块
使用官方SDK
"""
import os
import io
import base64
from volcengine.ApiInfo import ApiInfo
from volcengine.Credentials import Credentials
from volcengine.base.Service import Service
from volcengine.common.ServiceInfo import ServiceInfo

class VolcengineTTS:
    """火山引擎TTS客户端"""

    def __init__(self, appid="", token="", cluster="volcengine_tts"):
        self.appid = appid or os.getenv("DOUBAO_TTS_APPID", "doubao_tts")
        self.token = token or os.getenv("DOUBAO_TTS_TOKEN", "")
        self.cluster = cluster

        # TTS API配置
        self.service_info = ServiceInfo(
            'openspeech.bytedance.com',
            Credentials('', '', 'volcengine', 'cn-beijing'),
            5000,
            5
        )
        self.api_info = ApiInfo(
            'https://openspeech.bytedance.com/api/v1/tts',
            {},
            {},
            {}
        )
        self.service = Service(self.service_info, self.api_info)

    def synthesize(self, text, voice_type="zh_female_qingxin", speed=1.0):
        """合成语音"""
        body = {
            "app": {
                "appid": self.appid,
                "token": self.token,
                "cluster": self.cluster
            },
            "user": {"uid": "mickey_user"},
            "audio": {
                "voice_type": voice_type,
                "encoding": "mp3",
                "speed_ratio": speed,
                "volume_ratio": 1.0,
                "pitch_ratio": 1.0,
                "explicit_language": "zh"
            },
            "request": {
                "reqid": f"tts_{os.urandom(4).hex()}",
                "text": text,
                "operation": "submit"
            }
        }

        try:
            resp = self.service.post("", {}, body)
            resp_json = resp.json()

            if resp_json.get("code") == 3000:
                audio_data = base64.b64decode(resp_json["data"])
                return audio_data
            else:
                print(f"❌ TTS错误: {resp_json.get('message', '未知错误')}")
                return None
        except Exception as e:
            print(f"❌ TTS请求失败: {e}")
            return None

    def speak(self, text, voice_type="zh_female_qingxin", speed=1.0):
        """合成并播放语音"""
        import tempfile
        import subprocess

        audio_data = self.synthesize(text, voice_type, speed)
        if not audio_data:
            return False

        try:
            # 保存到临时文件
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                f.write(audio_data)
                tmp_path = f.name

            # 使用afplay播放
            subprocess.run(["afplay", tmp_path], capture_output=True)
            os.unlink(tmp_path)
            return True
        except Exception as e:
            print(f"❌ 播放失败: {e}")
            return False


# 测试
if __name__ == "__main__":
    from pathlib import Path

    # 加载配置
    env_file = Path.home() / '.mickey_voice/agents/.env'
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    k, v = line.strip().split('=', 1)
                    os.environ[k] = v

    tts = VolcengineTTS()
    print("🔊 测试TTS...")
    tts.speak("你好，我是米奇妙妙语音助手！")
