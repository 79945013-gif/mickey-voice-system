"""
豆包大模型对话模块
"""
import requests
import json
from typing import List, Dict, Optional, Iterator
from dataclasses import dataclass, field

from config import config


@dataclass
class Message:
    """对话消息"""
    role: str  # "system", "user", "assistant"
    content: str
    
    def to_dict(self) -> Dict:
        return {"role": self.role, "content": self.content}


class DoubaoChat:
    """豆包大模型对话客户端"""
    
    def __init__(self):
        self.api_key = config.doubao.model_api_key
        self.base_url = config.doubao.model_base_url
        self.model = config.doubao.model_name
        self.temperature = config.chat.temperature
        self.max_tokens = config.chat.max_tokens
        
        # 对话历史
        self.messages: List[Message] = []
        self.is_pet_mode = False  # 是否为小龙虾模式
        
        # 初始化系统提示词
        self._set_system_prompt()
    
    def _set_system_prompt(self):
        """设置系统提示词"""
        if self.is_pet_mode:
            prompt = config.chat.pet_prompt
        else:
            prompt = config.chat.system_prompt
        
        # 如果历史为空或第一条不是system，则添加
        if not self.messages or self.messages[0].role != "system":
            self.messages.insert(0, Message("system", prompt))
        else:
            self.messages[0].content = prompt
    
    def set_pet_mode(self, enabled: bool = True):
        """
        设置小龙虾模式
        
        Args:
            enabled: 是否启用小龙虾模式
        """
        self.is_pet_mode = enabled
        self._set_system_prompt()
        mode_name = "小龙虾" if enabled else "普通"
        print(f"🦞 已切换到{mode_name}模式")
    
    def clear_history(self):
        """清空对话历史"""
        self.messages = []
        self._set_system_prompt()
        print("🗑️ 对话历史已清空")
    
    def _trim_history(self):
        """修剪历史记录，保留最近的N轮对话"""
        # 保留system消息和最近N轮对话
        max_turns = config.chat.max_context_turns
        
        # 计算需要保留的消息数 (system + 最近N轮 * 2)
        keep_count = 1 + max_turns * 2
        
        if len(self.messages) > keep_count:
            # 保留system和最近的对话
            self.messages = [self.messages[0]] + self.messages[-(keep_count-1):]
    
    def chat(
        self,
        message: str,
        stream: bool = True
    ) -> str:
        """
        发送消息并获取回复
        
        Args:
            message: 用户消息
            stream: 是否使用流式输出
            
        Returns:
            AI的回复文本
        """
        if not self.api_key:
            return "❌ API Key未配置，请先设置DOUBAO_API_KEY环境变量"
        
        # 添加用户消息
        self.messages.append(Message("user", message))
        self._trim_history()
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": [m.to_dict() for m in self.messages],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": stream
        }
        
        try:
            if stream:
                return self._chat_stream(headers, payload)
            else:
                return self._chat_non_stream(headers, payload)
        except Exception as e:
            error_msg = f"❌ 对话请求失败: {e}"
            print(error_msg)
            return error_msg
    
    def _chat_stream(self, headers: Dict, payload: Dict) -> str:
        """流式对话"""
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            stream=True,
            timeout=60
        )
        response.raise_for_status()
        
        print("🤖 ", end="", flush=True)
        
        full_response = ""
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data = line[6:]
                    if data == '[DONE]':
                        break
                    
                    try:
                        chunk = json.loads(data)
                        delta = chunk['choices'][0]['delta']
                        if 'content' in delta:
                            content = delta['content']
                            print(content, end="", flush=True)
                            full_response += content
                    except:
                        pass
        
        print()  # 换行
        
        # 添加AI回复到历史
        if full_response:
            self.messages.append(Message("assistant", full_response))
        
        return full_response
    
    def _chat_non_stream(self, headers: Dict, payload: Dict) -> str:
        """非流式对话"""
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # 添加AI回复到历史
        self.messages.append(Message("assistant", content))
        
        return content
    
    def chat_with_voice(
        self,
        message: str,
        tts_client,
        stream: bool = True
    ) -> str:
        """
        对话并使用TTS播放回复
        
        Args:
            message: 用户消息
            tts_client: TTS客户端实例
            stream: 是否使用流式输出
            
        Returns:
            AI的回复文本
        """
        # 获取AI回复
        response = self.chat(message, stream=stream)
        
        # 如果回复成功，播放语音
        if response and not response.startswith("❌"):
            print("🔊 正在播放语音...")
            
            # 小龙虾模式使用更可爱的音色和语速
            if self.is_pet_mode:
                tts_client.speak(response, voice_type="zh_baby", speed=0.9)
            else:
                tts_client.speak(response)
        
        return response


# 全局对话实例
chat = DoubaoChat()


if __name__ == "__main__":
    # 测试对话
    print("🤖 豆包对话测试")
    print("-" * 50)
    
    # 普通模式测试
    print("\n【普通模式】")
    response = chat.chat("你好，请介绍一下你自己")
    
    # 小龙虾模式测试
    print("\n【小龙虾模式】")
    chat.set_pet_mode(True)
    response = chat.chat("你是谁呀？")
