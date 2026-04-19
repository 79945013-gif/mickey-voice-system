#!/usr/bin/env python3
"""
🎙️ 米奇妙妙语音对话系统
统一语音中枢 - 让所有智能体都能语音聊天
"""
import os
import sys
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

# 优先使用系统TTS
try:
    from system_tts import tts as voice_tts
    print("✅ 使用系统TTS")
except ImportError:
    try:
        from volcengine_tts import VolcengineTTS as voice_tts
        voice_tts = voice_tts()
        print("✅ 使用火山引擎TTS")
    except:
        voice_tts = None
        print("⚠️ TTS不可用")

from doubao_chat import chat


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🎙️  米奇妙妙语音对话系统  v2.0                          ║
║                                                              ║
║     所有智能体统一语音中枢                                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)


def speak(text):
    """朗读文本"""
    if voice_tts:
        try:
            voice_tts.speak(text)
        except Exception as e:
            print(f"   ⚠️ 语音播放失败: {e}")


def run_voice_chat():
    """运行语音对话"""
    print_banner()
    print(f"✅ 配置加载成功")
    print(f"🤖 模型: {os.environ.get('DOUBAO_MODEL', 'doubao-1.5-pro-32k-250115')}")

    voices = voice_tts.list_voices() if hasattr(voice_tts, 'list_voices') else []
    chinese = [v for v in voices if any(c in v.lower() for c in ['ting', 'mei', 'yu'])]
    if chinese:
        print(f"🎵 当前音色: {chinese[0]}")

    print()
    print("💡 输入文字对话，输入 /quit 退出")
    print("-" * 50)

    while True:
        try:
            user_input = input("\n🎤 你: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['/quit', '/exit', '退出', 'q']:
                print("👋 再见！")
                break

            if user_input.startswith('/'):
                cmd = user_input.lower()
                if cmd == '/help':
                    print("""
📖 命令：
  /quit   - 退出
  /voice  - 测试语音
  /clear  - 清空对话历史
  /voices - 列出可用音色
""")
                elif cmd == '/voice':
                    speak("你好，语音系统正常工作！")
                elif cmd == '/clear':
                    chat.clear_history()
                    print("✅ 对话历史已清空")
                elif cmd == '/voices':
                    if hasattr(voice_tts, 'list_voices'):
                        all_v = voice_tts.list_voices()
                        cn = [v for v in all_v if any(c in v.lower() for c in ['ting', 'mei', 'yu', 'yun'])]
                        print(f"可用中文音色: {cn}")
                continue

            # AI对话
            print("🤖 米奇思考中...", end="", flush=True)
            response = chat.chat(user_input)
            print(f"\r🤖 米奇: {response}")

            # 语音播报
            speak(response)

        except KeyboardInterrupt:
            print("\n\n👋 再见！")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}")


def test_system():
    """测试系统"""
    print_banner()
    print("🧪 系统测试")
    print("-" * 50)

    # 测试对话
    print("\n1. 测试AI对话...")
    response = chat.chat("你好")
    print(f"   ✅ AI回复: {response}")

    # 测试语音
    print("\n2. 测试语音合成...")
    if voice_tts:
        speak("你好，语音系统正常工作！")
        print("   ✅ 语音播放成功")
    else:
        print("   ❌ 语音不可用")

    print("\n" + "=" * 50)
    print("✅ 测试完成！")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        test_system()
    else:
        run_voice_chat()
