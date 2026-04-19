"""
系统TTS语音合成模块
使用macOS系统语音(say命令)作为替代
"""
import os
import subprocess
import tempfile


class SystemTTS:
    """系统TTS客户端"""

    def __init__(self, voice=None, speed=180):
        # macOS可用音色
        self.voices = {
            'tingting': 'Ting-Ting',      # 女生-清脆
            'mei-jia': 'Mei-Jia',        # 女生
            'yunyang': 'YunYang',        # 男生
            'xiaoyu': 'Yu',               # 女生
            'anchor': 'Anchor',          # 新闻腔
            '成年女性': 'Ting-Ting',
            '成年男性': 'YunYang',
            '儿童': 'Ting-Ting',
        }
        self.voice = voice or 'Ting-Ting'
        self.speed = speed  # 字/分钟

    def speak(self, text, voice=None):
        """使用系统语音朗读"""
        voice_name = voice or self.voice

        try:
            # 检查语音是否可用
            result = subprocess.run(
                ['say', '-v', '?'],
                capture_output=True,
                text=True
            )
            available_voices = result.stdout

            # 选择一个可用的中文语音
            chinese_voices = ['Ting-Ting', 'Mei-Jia', 'YunYang', 'Yu', 'TingTing']
            selected_voice = None
            for cv in chinese_voices:
                if cv in available_voices:
                    selected_voice = cv
                    break

            if not selected_voice:
                selected_voice = 'Ting-Ting'  # 默认

            # 使用say命令朗读
            subprocess.run(
                ['say', '-v', selected_voice, '-r', str(self.speed), text],
                capture_output=True
            )
            return True
        except Exception as e:
            print(f"❌ 系统TTS失败: {e}")
            return False

    def list_voices(self):
        """列出可用语音"""
        result = subprocess.run(
            ['say', '-v', '?'],
            capture_output=True,
            text=True
        )
        voices = []
        for line in result.stdout.split('\n'):
            if line.strip():
                voices.append(line.split()[0])
        return voices


# 全局实例
tts = SystemTTS()


if __name__ == "__main__":
    print("🎙️ 系统TTS测试")
    print("-" * 40)

    # 列出可用语音
    voices = tts.list_voices()
    chinese = [v for v in voices if any(c in v.lower() for c in ['ting', 'mei', 'yun', 'yu'])]
    print(f"可用中文语音: {chinese[:5]}")

    # 测试朗读
    print("\n🔊 正在朗读...")
    tts.speak("你好，我是米奇妙妙语音助手！")
    print("✅ 完成")
