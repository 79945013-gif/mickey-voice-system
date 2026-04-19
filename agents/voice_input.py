"""
语音输入模块 - 录音和语音识别
"""
import wave
import tempfile
import os
from typing import Optional, Callable
import threading
import time

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    print("⚠️ pyaudio未安装，语音输入功能不可用")
    print("   安装命令: pip install pyaudio")

from config import config


class VoiceRecorder:
    """语音录音器"""
    
    def __init__(self):
        self.sample_rate = config.audio.sample_rate
        self.channels = config.audio.channels
        self.chunk_size = config.audio.chunk_size
        self.format = pyaudio.paInt16 if PYAUDIO_AVAILABLE else None
        
        self.is_recording = False
        self.audio_frames = []
        self.stream = None
        self.audio = None
    
    def start_recording(self):
        """开始录音"""
        if not PYAUDIO_AVAILABLE:
            print("❌ pyaudio未安装，无法录音")
            return False
        
        if self.is_recording:
            print("⚠️ 正在录音中...")
            return False
        
        try:
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            self.is_recording = True
            self.audio_frames = []
            
            # 在后台线程录音
            self.record_thread = threading.Thread(target=self._record)
            self.record_thread.start()
            
            print("🎙️ 开始录音... (按Enter停止)")
            return True
            
        except Exception as e:
            print(f"❌ 录音启动失败: {e}")
            return False
    
    def _record(self):
        """录音循环"""
        while self.is_recording:
            try:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                self.audio_frames.append(data)
            except Exception as e:
                print(f"⚠️ 录音错误: {e}")
                break
    
    def stop_recording(self) -> Optional[str]:
        """
        停止录音并保存
        
        Returns:
            保存的音频文件路径
        """
        if not self.is_recording:
            return None
        
        self.is_recording = False
        
        # 等待录音线程结束
        if hasattr(self, 'record_thread'):
            self.record_thread.join(timeout=1)
        
        # 关闭流
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        if self.audio:
            self.audio.terminate()
        
        # 保存音频文件
        if self.audio_frames:
            temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            with wave.open(temp_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format) if self.audio else 2)
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(self.audio_frames))
            
            print(f"✅ 录音已保存: {temp_path}")
            return temp_path
        
        return None
    
    def record_for_seconds(self, seconds: float, show_progress: bool = True) -> Optional[str]:
        """
        录音指定秒数
        
        Args:
            seconds: 录音时长（秒）
            show_progress: 是否显示进度
            
        Returns:
            音频文件路径
        """
        if not PYAUDIO_AVAILABLE:
            print("❌ pyaudio未安装，无法录音")
            return None
        
        try:
            audio = pyaudio.PyAudio()
            stream = audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            if show_progress:
                print(f"🎙️ 录音中 {seconds}秒 ", end="", flush=True)
            else:
                print(f"🎙️ 录音 {seconds} 秒...")
            
            frames = []
            
            num_chunks = int(self.sample_rate / self.chunk_size * seconds)
            for i in range(num_chunks):
                data = stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(data)
                if show_progress and i % 10 == 0:
                    print(".", end="", flush=True)
            
            if show_progress:
                print(" ✅")
            
            stream.stop_stream()
            stream.close()
            audio.terminate()
            
            # 保存
            temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            with wave.open(temp_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(frames))
            
            if not show_progress:
                print("✅ 录音完成")
            return temp_path
            
        except Exception as e:
            print(f"❌ 录音失败: {e}")
            return None


class SimpleASR:
    """简单的语音识别（使用豆包ASR或本地whisper）"""
    
    def __init__(self):
        self.appid = config.doubao.asr_appid
        self.token = config.doubao.asr_token
        
        # 导入ASR模块
        try:
            from doubao_asr import asr
            self.asr = asr
            self.has_asr = True
        except ImportError:
            self.has_asr = False
    
    def recognize(self, audio_path: str) -> str:
        """
        识别音频文件
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            识别文本
        """
        if self.has_asr and self.asr.is_available():
            result = self.asr.recognize(audio_path)
            return result if result else "[语音识别失败]"
        
        return "[语音识别功能需要配置ASR服务]"


class VoiceInput:
    """语音输入管理器"""
    
    def __init__(self):
        self.recorder = VoiceRecorder()
        self.asr = SimpleASR()
    
    def record_and_transcribe(self, seconds: float = 5.0) -> str:
        """
        录音并转文字
        
        Args:
            seconds: 录音时长
            
        Returns:
            识别到的文字
        """
        audio_path = self.recorder.record_for_seconds(seconds)
        
        if audio_path:
            text = self.asr.recognize(audio_path)
            # 清理临时文件
            os.unlink(audio_path)
            return text
        
        return ""
    
    def interactive_record(self) -> str:
        """
        交互式录音 - 按Enter开始，再按Enter结束
        
        Returns:
            识别到的文字
        """
        input("按 Enter 开始录音...")
        
        if self.recorder.start_recording():
            input()
            audio_path = self.recorder.stop_recording()
            
            if audio_path:
                text = self.asr.recognize(audio_path)
                os.unlink(audio_path)
                return text
        
        return ""


# 全局实例
voice_input = VoiceInput()


if __name__ == "__main__":
    print("🎤 语音输入测试")
    print("-" * 50)
    
    if PYAUDIO_AVAILABLE:
        # 测试录音
        audio_file = voice_input.recorder.record_for_seconds(3)
        if audio_file:
            print(f"录音文件: {audio_file}")
            # 清理
            os.unlink(audio_file)
    else:
        print("请先安装pyaudio: pip install pyaudio")
