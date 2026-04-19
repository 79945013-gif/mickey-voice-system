"""
豆包AI + TTS 语音对话系统配置
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class DoubaoConfig:
    """豆包API配置"""
    # 大模型API配置
    model_api_key: str = ""  # 豆包大模型API Key
    model_base_url: str = "https://ark.cn-beijing.volces.com/api/v3"
    model_name: str = "doubao-pro-32k-241215"  # 或其他可用模型
    
    # TTS配置
    tts_appid: str = ""  # TTS应用ID
    tts_token: str = ""  # TTS访问令牌
    tts_cluster: str = ""  # TTS集群信息
    tts_base_url: str = "https://openspeech.bytedance.com/api/v1/tts"
    
    # 语音识别配置（可选，用于语音输入）
    asr_appid: str = ""
    asr_token: str = ""
    

@dataclass
class AudioConfig:
    """音频配置"""
    # 录音配置
    sample_rate: int = 16000
    channels: int = 1
    chunk_size: int = 1024
    format: str = "int16"
    
    # TTS音频配置
    tts_voice_type: str = "zh_female_qingxin"  # 默认音色-女声清新
    tts_speed_ratio: float = 1.0  # 语速 0.8-2.0
    tts_loudness_ratio: float = 1.0  # 音量 0.5-2.0
    tts_explicit_language: str = "zh"  # 中文为主
    
    # 输出音频配置
    output_sample_rate: int = 24000
    output_format: str = "mp3"


@dataclass
class ChatConfig:
    """对话配置"""
    # 系统提示词
    system_prompt: str = """你是一个友好、有趣的AI助手。你可以：
1. 和用户进行自然对话
2. 回答各种问题
3. 讲故事、聊天、陪伴
4. 当"小龙虾"说话时，你要用可爱、简单的方式回应，像和小朋友说话一样

请保持回答简洁自然，适合语音播报。"""
    
    # 小龙虾专用提示词
    pet_prompt: str = """现在和你对话的是"小龙虾"（一只可爱的宠物或小朋友）。
请用以下方式回应：
- 语气亲切、温柔、可爱
- 使用简单易懂的语言
- 多用拟声词和生动的描述
- 可以问一些有趣的问题互动
- 适当使用"呀"、"呢"、"哦"等语气词"""
    
    # 对话参数
    max_context_turns: int = 10  # 保留最近10轮对话
    temperature: float = 0.7
    max_tokens: int = 500


class Config:
    """全局配置"""
    def __init__(self):
        self.doubao = DoubaoConfig()
        self.audio = AudioConfig()
        self.chat = ChatConfig()
        
        # 从环境变量加载配置
        self._load_from_env()
    
    def _load_from_env(self):
        """从环境变量加载配置"""
        # 大模型配置
        self.doubao.model_api_key = os.getenv("DOUBAO_API_KEY", self.doubao.model_api_key)
        self.doubao.model_name = os.getenv("DOUBAO_MODEL", self.doubao.model_name)
        
        # TTS配置 - 支持使用AK/SK方式
        self.doubao.tts_appid = os.getenv("DOUBAO_TTS_APPID", self.doubao.tts_appid)
        self.doubao.tts_token = os.getenv("DOUBAO_TTS_TOKEN", self.doubao.tts_token)
        self.doubao.tts_cluster = os.getenv("DOUBAO_TTS_CLUSTER", self.doubao.tts_cluster)
        
        # 如果没有配置TTS Token，尝试使用API Key
        if not self.doubao.tts_token and self.doubao.model_api_key:
            self.doubao.tts_token = self.doubao.model_api_key
        
        # ASR配置
        self.doubao.asr_appid = os.getenv("DOUBAO_ASR_APPID", self.doubao.asr_appid)
        self.doubao.asr_token = os.getenv("DOUBAO_ASR_TOKEN", self.doubao.asr_token)
    
    def is_configured(self) -> bool:
        """检查必要配置是否已设置"""
        return all([
            self.doubao.model_api_key,
            self.doubao.tts_appid,
            self.doubao.tts_token,
            self.doubao.tts_cluster
        ])


# 全局配置实例
config = Config()
