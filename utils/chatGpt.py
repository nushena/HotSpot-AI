import requests
import os
from dotenv import load_dotenv
import json
import logging
import time
import threading

log = logging.getLogger(__name__)

class ChatGpt:
    def __init__(self):
        load_dotenv()
        self.choice=[]
        self.ZhipuKey = os.getenv('ZhipuKey')
        self.ZhipuModel = os.getenv('ZhipuModel')
        self.AiRules = os.getenv('AiRules')
        self.GeminiKey = os.getenv('GeminiKey')
        self.GeminiModel = os.getenv('GeminiModel')
        self.ModelScopeKey = os.getenv('ModelScopeKey')
        self.ModelScopeModel = os.getenv('ModelScopeModel')
        self.NvidiaKey = os.getenv('NvidiaKey')
        self.NvidiaModel = os.getenv('NvidiaModel')
        self.CustomApiUrl = os.getenv('CustomApiUrl')
        self.CustomApiKey = os.getenv('CustomApiKey')
        self.CustomApiModel = os.getenv('CustomApiModel')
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
            response = requests.post(url, headers=headers, json=data)
            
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
            response = requests.post(url, headers=headers, json=data)
            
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
            response = requests.post(url, headers=headers, json=data)
            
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
            response = requests.post(url, headers=headers, json=data)
            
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

    def customApi(self, name, text):
        try:
            if text is None:
                log.error(f"{name}热搜文本为空")
                return ""
            
            if not self.CustomApiUrl or not self.CustomApiKey or not self.CustomApiModel:
                log.error("Custom API 配置不完整")
                return ""
            url = self.CustomApiUrl + "/chat/completions"
            text = self._format_hot_item(name, text)
            
            headers = {
                "Authorization": f"Bearer {self.CustomApiKey}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.CustomApiModel,
                "messages": [
                    {"role": "user", "content": self.AiRules},
                    {"role": "user", "content": text}
                ]
            }
            
            log.info(f"正在调用自定义 API 模型 {self.CustomApiModel}")
            response = requests.post(url, headers=headers, json=data)
            
            if response.status_code != 200:
                log.error(f"自定义 API 请求失败，状态码: {response.status_code}")
                log.error(f"响应内容: {response.text}")
                return f""
            
            try:
                result = response.json()
            except json.JSONDecodeError as e:
                log.error(f"JSON 解析失败: {e}")
                log.error(f"响应内容: {response.text}")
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
            log.error(f"自定义 API 调用发生未知异常: {e}")
            return f""

    def testAI(self):
        log.info("正在测试AI模型")
        text=f"Please reply to me with 'hello' and say nothing else"
        results=[]
        
        # 测试智普AI
        zhipuTime1=time.time()
        zhipuResult=self.zhipu("测试", text)
        zhipuTime=time.time()-zhipuTime1
        if "hello" in zhipuResult:
            log.info(f"智普AI 回复: {zhipuResult} 耗时: {round(zhipuTime, 2)} 秒")
            results.append({"name": "智普AI", "result": zhipuResult, "time": zhipuTime})
        
        # 测试gemini
        geminiTime1=time.time()
        geminiResult=self.gemini("测试", text)
        geminiTime=time.time()-geminiTime1
        if "hello" in geminiResult:
            log.info(f"gemini 回复: {geminiResult} 耗时: {round(geminiTime, 2)} 秒")
            results.append({"name": "gemini", "result": geminiResult, "time": geminiTime})
        
        # 测试NVIDIA
        nvidiaTime1=time.time()
        nvidiaResult=self.nvidia("测试", text)
        nvidiaTime=time.time()-nvidiaTime1
        if "hello" in nvidiaResult:
            log.info(f"NVIDIA 回复: {nvidiaResult} 耗时: {round(nvidiaTime, 2)} 秒")
            results.append({"name": "NVIDIA", "result": nvidiaResult, "time": nvidiaTime})
        
        # 测试自定义API
        customTime1=time.time()
        customResult=self.customApi("测试", text)
        customTime=time.time()-customTime1
        if "hello" in customResult:
            log.info(f"自定义API 回复: {customResult} 耗时: {round(customTime, 2)} 秒")
            results.append({"name": "自定义API", "result": customResult, "time": customTime})
        
        # 按照耗时从快到慢排序
        results.sort(key=lambda x: x["time"])
        # 将排序后的结果添加到self.choice
        self.choice=results
        log.info(f"测速完成，共 {len(results)} 个模型可用，按速度排序: {[r['name'] for r in results]}")

    def tellAI(self, name, text):
        for item in self.choice:
            model_name = item["name"]
            log.info(f"尝试使用模型: {model_name}")
            
            result = ""
            if model_name == "智普AI":
                result = self.zhipu(name, text)
            elif model_name == "femini":
                result = self.gemini(name, text)
            elif model_name == "NVIDIA":
                result = self.nvidia(name, text)
            elif model_name == "自定义API":
                result = self.customApi(name, text)
            else:
                log.warning(f"未知模型: {model_name}")
                continue
            
            if result:
                log.info(f"模型 {model_name} 调用成功")
                return result
            else:
                log.warning(f"模型 {model_name} 调用失败，尝试下一个模型")
        
        log.error("所有模型调用失败！")
        return ""

            
