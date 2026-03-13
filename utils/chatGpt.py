import requests
import os
from dotenv import load_dotenv
import json
import logging
import time

log = logging.getLogger(__name__)

class ChatGpt:
    def __init__(self):
        load_dotenv()
        self.ZhipuKey = os.getenv('ZhipuKey')
        self.ZhipuModel = os.getenv('ZhipuModel')
        self.AiRules = os.getenv('AiRules')
        self.GeminiKey = os.getenv('GeminiKey')
        self.GeminiModel = os.getenv('GeminiModel')
        self.ModelScopeKey = os.getenv('ModelScopeKey')
        self.ModelScopeModel = os.getenv('ModelScopeModel')
        self.NvidiaKey = os.getenv('NvidiaKey')
        self.NvidiaModel = os.getenv('NvidiaModel')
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
                    f"热搜 {post['rank']},"
                    f"标题: {post['title']},"
                    f"热度: {post['tweetCount']},"
                    f"链接: {post['url']},"
                    f"排名变化:{post['rankUp']},"
                    f"排名变化值:{post['rankDiff']},"
                    f"子热搜:{post['childBuzz']},"
                    f"类型:{post['genre']},"
                    f"Tavily搜索总结:{post['Tavily_result']}"
                )
                update_text_list.append(formatted_text)
            return "\n".join(update_text_list)
        if name == "getdaytrends":
            update_text_list = []
            for post in text:
                formatted_text = (
                    f"热搜 {post['rank']},"
                    f"标题: {post['title']},"
                    f"Tavily搜索总结:{post['Tavily_result']}"
                )
                update_text_list.append(formatted_text)
            return "\n".join(update_text_list)
        return str(text)

    def zhipu(self, name, text):
        try:
            if text is None:
                log.error(f"{name}热搜文本为空")
                return ""
            
            url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
            text = self._format_hot_item(name, text)
            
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
            time1 = time.time()
            response = requests.post(url, headers=headers, json=data)
            time2 = time.time()
            log.info(f"模型 {self.ZhipuModel} 调用耗时: {round(time2 - time1, 2)} 秒")
            
            if response.status_code != 200:
                log.error(f"智谱API请求失败，状态码: {response.status_code}")
                return f""
            
            try:
                result = response.json()
            except json.JSONDecodeError as e:
                log.error(f"JSON解析失败: {e}")
                return f""
            
            try:
                content = result['choices'][0]['message']['content']
            except (KeyError, IndexError) as e:
                log.error(f"响应数据结构异常: {e}")
                log.error(f"响应内容: {result}")
                return f""
            
            return content
            
        except requests.exceptions.RequestException as e:
            log.error(f"网络请求异常: {e}")
            return f""
        except Exception as e:
            log.error(f"智谱API调用发生未知异常: {e}")
            return f""

    def gemini(self, name, text):
        try:
            if text is None:
                log.error(f"{name}热搜文本为空")
                return ""
            
            url = "https://generativelanguage.googleapis.com/v1beta/models/" + self.GeminiModel + ":generateContent"
            text = self._format_hot_item(name, text)
            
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
            time1 = time.time()
            response = requests.post(url, headers=headers, json=data)
            time2 = time.time()
            log.info(f"模型 {self.GeminiModel} 调用耗时: {round(time2 - time1, 2)} 秒")
            
            if response.status_code == 429:
                log.error(f"Gemini API 配额超限 (429)")
                try:
                    error_data = response.json()
                    if 'error' in error_data and 'details' in error_data['error']:
                        for detail in error_data['error']['details']:
                            if '@type' in detail and 'QuotaFailure' in detail['@type']:
                                log.error(f"配额详情: {detail}")
                                return f""
                except:
                    pass
                return f""
            
            if response.status_code != 200:
                log.error(f"Gemini API 请求失败，状态码: {response.status_code}")
                return f""
            
            try:
                result = response.json()
            except json.JSONDecodeError as e:
                log.error(f"JSON 解析失败: {e}")
                return f""
            
            try:
                content = result['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError) as e:
                log.error(f"响应数据结构异常: {e}")
                log.error(f"响应内容: {result}")
                return f""
            
            return content
            
        except requests.exceptions.RequestException as e:
            log.error(f"网络请求异常: {e}")
            return f""
        except Exception as e:
            log.error(f"Gemini API 调用发生未知异常: {e}")
            return f""

    def modelscope(self, name, text):
        try:
            if text is None:
                log.error(f"{name}热搜文本为空")
                return ""
            
            url = "https://api-inference.modelscope.cn/v1/chat/completions"
            text = self._format_hot_item(name, text)
            
            headers = {
                "Authorization": f"Bearer {self.ModelScopeKey}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.ModelScopeModel,
                "messages": [
                    {"role": "user", "content": self.AiRules},
                    {"role": "user", "content": text}
                ]
            }
            
            log.info(f"正在调用模型 {self.ModelScopeModel}")
            time1 = time.time()
            response = requests.post(url, headers=headers, json=data)
            time2 = time.time()
            log.info(f"模型 {self.ModelScopeModel} 调用耗时: {round(time2 - time1, 2)} 秒")
            
            if response.status_code != 200:
                log.error(f"ModelScope API请求失败，状态码: {response.status_code}")
                return f""
            
            try:
                result = response.json()
            except json.JSONDecodeError as e:
                log.error(f"JSON解析失败: {e}")
                return f""
            
            try:
                content = result['choices'][0]['message']['content']
            except (KeyError, IndexError) as e:
                log.error(f"响应数据结构异常: {e}")
                log.error(f"响应内容: {result}")
                return f""
            
            return content
            
        except requests.exceptions.RequestException as e:
            log.error(f"网络请求异常: {e}")
            return f""
        except Exception as e:
            log.error(f"ModelScope API调用发生未知异常: {e}")
            return f""

    def nvidia(self, name, text):
        try:
            if text is None:
                log.error(f"{name}热搜文本为空")
                return ""
            
            url = "https://integrate.api.nvidia.com/v1/chat/completions"
            text = self._format_hot_item(name, text)
            
            headers = {
                "Authorization": f"Bearer {self.NvidiaKey}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.NvidiaModel,
                "messages": [
                    {"role": "user", "content": self.AiRules},
                    {"role": "user", "content": text}
                ]
            }
            
            log.info(f"正在调用模型 {self.NvidiaModel}")
            time1 = time.time()
            response = requests.post(url, headers=headers, json=data)
            time2 = time.time()
            log.info(f"模型 {self.NvidiaModel} 调用耗时: {round(time2 - time1, 2)} 秒")
            
            if response.status_code != 200:
                log.error(f"NVIDIA API请求失败，状态码: {response.status_code}")
                return f""
            
            try:
                result = response.json()
            except json.JSONDecodeError as e:
                log.error(f"JSON解析失败: {e}")
                return f""
            
            try:
                content = result['choices'][0]['message']['content']
            except (KeyError, IndexError) as e:
                log.error(f"响应数据结构异常: {e}")
                log.error(f"响应内容: {result}")
                return f""
            
            return content
            
        except requests.exceptions.RequestException as e:
            log.error(f"网络请求异常: {e}")
            return f""
        except Exception as e:
            log.error(f"NVIDIA API调用发生未知异常: {e}")
            return f""

