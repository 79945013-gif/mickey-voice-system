#!/usr/bin/env python3
"""
🎙️ 米奇妙妙智能语音助手
唤醒词：嗨，米奇
"""
import os
import sys
import time
import select
from pathlib import Path

# ========== 加载配置 ==========
home = Path.home()
env_file = home / '.mickey_voice' / 'agents' / '.env'
module_dir = home / '.mickey_voice' / 'agents'

if env_file.exists():
    with open(env_file) as f:
        for line in f:
            if '=' in line and not line.strip().startswith('#'):
                parts = line.strip().split('=', 1)
                if len(parts) == 2:
                    os.environ[parts[0]] = parts[1]

sys.path.insert(0, str(module_dir))

from doubao_chat import chat
from system_tts import tts
from wake_word import WakeWordDetector, WAKE_PHRASE


class MickeyAssistant:
    """米奇妙妙语音助手"""

    def __init__(self):
        self.wake_detector = WakeWordDetector(wake_callback=self.on_wake)
        self.conversation_active = True
        self.last_input_time = time.time()

    def print_banner(self):
        print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🎙️  米奇妙妙智能语音助手  v2.0                          ║
║                                                              ║
║     说 "嗨，米奇" 唤醒我                                     ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

    def on_wake(self):
        """唤醒回调"""
        print()
        speak("你好！我是米奇，请说话")
        self.conversation_active = True

    def speak(self, text):
        """朗读文本"""
        try:
            tts.speak(text)
        except Exception as e:
            print(f"   ⚠️ 语音播放失败: {e}")

    def process_command(self, text):
        """处理命令"""
        text = text.strip().lower()

        if text in ['/quit', '/exit', '退出', 'q']:
            speak("好的，再见！")
            return False

        if text == '/help':
            print("""
📖 命令：
  /quit  - 退出助手
  /clear - 清空对话历史
  /voice - 测试语音
  /help  - 显示帮助
            """)
            return True

        if text == '/voice':
            self.speak("语音系统正常工作！")
            return True

        if text == '/clear':
            chat.clear_history()
            print("✅ 对话历史已清空")
            return True

        return None

    def chat_loop(self):
        """对话循环"""
        print("📝 输入你的问题（或说 '退出' 结束对话）：")
        print("-" * 50)

        while True:
            try:
                # 显示提示
                if select.select([sys.stdin], [], [], 0.5)[0]:
                    user_input = input("\n🎤 你: ").strip()
                    if user_input:
                        self.last_input_time = time.time()
                else:
                    time.sleep(0.1)
                    continue

                if not user_input:
                    continue

                # 检查是否是命令
                if user_input.startswith('/'):
                    result = self.process_command(user_input)
                    if result is False:
                        break
                    continue

                # 检查是否退出
                if user_input.lower() in ['退出', '结束', '再见', '拜拜']:
                    speak("好的，再见！有什么需要随时叫我")
                    break

                # AI对话
                print("🤖 米奇思考中...", end="", flush=True)
                try:
                    response = chat.chat(user_input)
                    print(f"\r🤖 米奇: {response}")
                    self.speak(response)
                except Exception as e:
                    print(f"\r❌ 对话出错: {e}")

            except KeyboardInterrupt:
                print("\n\n👋 对话结束，说 '嗨，米奇' 重新唤醒")
                break
            except Exception as e:
                print(f"\n❌ 错误: {e}")

    def run(self):
        """运行助手"""
        self.print_banner()

        # 启动唤醒监听
        self.wake_detector.start()

        print("💡 说 '嗨，米奇' 来唤醒我")
        print("💡 按 Ctrl+C 进入对话模式")
        print()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n切换到对话模式...")
            self.wake_detector.stop()
            self.chat_loop()

        print("\n👋 再见！")


def speak(text):
    """朗读文本"""
    try:
        tts.speak(text)
    except:
        pass


if __name__ == "__main__":
    assistant = MickeyAssistant()
    assistant.run()
