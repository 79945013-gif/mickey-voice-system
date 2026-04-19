#!/usr/bin/env python3
"""
🎙️ 唤醒词检测模块
监听"嗨，米奇"唤醒语音助手
"""
import os
import time
import threading
import speech_recognition as sr
from pathlib import Path

# 唤醒词
WAKE_WORDS = ["嗨，米奇", "嗨米奇", "米奇", "hi miki", "hey mickey"]
WAKE_PHRASE = "嗨，米奇"


class WakeWordDetector:
    """唤醒词检测器"""

    def __init__(self, wake_callback=None):
        self.running = False
        self.wake_callback = wake_callback
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()

        # 调整识别灵敏度
        self.recognizer.energy_threshold = 300
        self.recognizer.pause_threshold = 0.5

    def listen_loop(self):
        """持续监听循环"""
        with self.microphone as source:
            print("👂 正在校准环境噪音...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print(f"✅ 监听唤醒词：'{WAKE_PHRASE}'")
            print("   说 '嗨，米奇' 来唤醒我")
            print()

        while self.running:
            try:
                with self.microphone as source:
                    print("🎤 等待唤醒...", end="\r")
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)

                # 尝试识别
                try:
                    text = self.recognizer.recognize_google(audio, language='zh-CN')
                    text_lower = text.lower()

                    # 检查是否包含唤醒词
                    for wake_word in WAKE_WORDS:
                        if wake_word.lower() in text_lower or text_lower in wake_word.lower():
                            print(f"\r🌟 唤醒成功：'{text}'")
                            if self.wake_callback:
                                self.wake_callback()
                            time.sleep(0.5)
                            break

                except sr.UnknownValueError:
                    pass  # 没听清楚，继续监听
                except sr.RequestError:
                    print("\r⚠️ 语音识别服务不可用")
                    time.sleep(2)

            except sr.WaitTimeoutError:
                pass  # 超时，继续监听
            except Exception as e:
                print(f"\r⚠️ 监听异常: {e}")
                time.sleep(1)

    def start(self):
        """启动监听"""
        self.running = True
        self.thread = threading.Thread(target=self.listen_loop, daemon=True)
        self.thread.start()
        print("🔔 唤醒监听已启动")

    def stop(self):
        """停止监听"""
        self.running = False
        print("🔕 唤醒监听已关闭")


def wake_up():
    """唤醒时的回调"""
    print("🌟 " + "=" * 40)
    print(f"   你好！我是米奇，有什么可以帮你的？")
    print("=" * 41)
    speak("你好！我是米奇，有什么可以帮你的？")


def speak(text):
    """简单朗读"""
    try:
        os.system(f'say -v Tingting "{text}"')
    except:
        pass


def test_wake():
    """测试唤醒功能"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                 🎙️ 唤醒词测试模式                          ║
╚══════════════════════════════════════════════════════════════╝
    """)

    detector = WakeWordDetector(wake_callback=wake_up)
    detector.start()

    try:
        print("按 Ctrl+C 退出测试")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 退出测试")
        detector.stop()


if __name__ == "__main__":
    test_wake()
