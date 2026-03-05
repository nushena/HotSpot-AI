import requests
import os
from dotenv import load_dotenv
import json
import logging

log = logging.getLogger(__name__)

class ChatGpt:
    def __init__(self):
        load_dotenv()
        self.ZhipuKey = os.getenv('ZhipuKey')
        self.ZhipuModel = os.getenv('ZhipuModel')
        self.AiRules = os.getenv('AiRules')
        self.GeminiKey = os.getenv('GeminiKey')
        self.GeminiModel = os.getenv('GeminiModel')
        pass
    def _format_hot_item(self,name, text=None):
        if text is None:
            return ""
        if name in ["weibo","douyin"]:
            text_json = None
            
            try:
                if isinstance(text, list):
                    text_json = text
                elif hasattr(text, 'json'):
                    text_json = text.json()
                elif isinstance(text, str):
                    text_json = json.loads(text)
                else:
                    log.error(f"不支持的输入类型: {type(text)}")
                    return ""
            except Exception as e:
                log.error(f"数据解析失败,返回原始数据: {e}")
                return text
            
            update_text_list = []
            for item in text_json:
                index = item['index']
                update_time = item['update_time']
                title = item['title']
                hot_value = item['hot_value']
                ai_tavily = item['ai_Tavily']
                
                formatted_text = (
                    f"热搜 {index},"
                    f"标题:{title},"
                    f"热度:{hot_value},"
                    f"Tavily搜索总结:{ai_tavily}"
                )
                update_text_list.append(formatted_text)

            return "\n".join(update_text_list)
        if name == "reddit":
            update_text_list = []
            for index, post in enumerate(text, 1):
                formatted_text = (
                    f"热搜 {index},"
                    f"标题: {post['title']},"
                    f"热度: {post['score']},"
                    f"作者: {post['author']},"
                    f"链接: {post['url']},"
                    f"Tavily搜索总结:{post['Tavily_result']}"
                )
                update_text_list.append(formatted_text)
            return "\n".join(update_text_list)
        if name == "yahoojp":
            update_text_list = []
            for post in text:
                formatted_text = (
                    f"热搜 {post['index']},"
                    f"标题: {post['title']},"
                    f"链接: {post['url']},"
                    f"Tavily搜索总结:{post['Tavily_result']}"
                )
                update_text_list.append(formatted_text)
            return "\n".join(update_text_list)
        return text

    def zhipu(self, name, text):
        if text is None:
            log.error(f"{name}热搜文本为空")
            return ""
        url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        text=self._format_hot_item(name,text)
        headers = {
            "Authorization": f"Bearer {self.ZhipuKey}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.ZhipuModel,
            "messages": [
                {"role": "user", "content": self.AiRules},
                {"role": "user", "content": text}
            ]
        }
        log.info(f"正在调用模型 {self.ZhipuModel}")
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return f"请求失败: {response.status_code}, {response.text}"

    def gemini(self,name, text):
        if text is None:
            log.error(f"{name}热搜文本为空")
            return ""
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + self.GeminiModel + ":generateContent"
        text = self._format_hot_item(name,text)
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.GeminiKey
        }
        data = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": self.AiRules + "\n\n" + text
                        }
                    ]
                }
            ]
        }
        log.info(f"正在调用模型 {self.GeminiModel}")
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            return result['candidates'][0]['content']['parts'][0]['text']
        else:
            return f"请求失败: {response.status_code}, {response.text}"