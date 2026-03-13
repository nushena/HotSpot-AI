from tavily import TavilyClient
import os
from dotenv import load_dotenv
import ast
import logging

log = logging.getLogger(__name__)

class AiSearch:
    def __init__(self):
        load_dotenv()
        self.tavily_key_index = 0
        self.tavily_keys = [
            os.getenv("TavilyKey1"),
            os.getenv("TavilyKey2"),
            os.getenv("TavilyKey3"), 
        ]
        self.client = TavilyClient(self.tavily_keys[self.tavily_key_index])
        

    def Tavily(self, search_text):
        try:
            search_text_clear=f"请总结此词条内容:{search_text}"
            search_response = self.client.search(
                query=search_text_clear,
                include_answer="advanced",
                search_depth="advanced"
            )
            # log.debug(search_response)

            # 搜索到的答案
            search_answer=search_response.get('answer', '')
            # log.debug(search_answer)

            # 搜索到的网页
            # search_answer=search_response['results']
            # for item in search_answer:
            #     log.debug(item['title'], item['url'], item['content'])
            
            # 检查多种可能的错误情况
            error_indicators = [
                "your plan's set usage limit",
                "usage limit",
                "rate limit",
                "quota exceeded",
                "exceeded your current quota",
                "too many requests"
            ]
            
            has_error = any(indicator.lower() in search_answer.lower() for indicator in error_indicators)
            
            if has_error:
                if self.tavily_key_index >= len(self.tavily_keys) - 1:
                    log.error(f"所有Tavily API密钥均已用完，无法切换。当前密钥索引: {self.tavily_key_index}")
                    log.error(f"错误响应: {search_answer}")
                    return ""
                
                self.tavily_key_index += 1
                log.error(f"Tavily API调用次数超过限制，已切换到第{self.tavily_key_index}个API密钥")
                log.error(f"错误响应: {search_answer}")
                self.client = TavilyClient(self.tavily_keys[self.tavily_key_index])
                return self.Tavily(search_text)  # 递归调用

            return search_answer
        except Exception as e:
            error_message = str(e)
            log.error(f"Tavily API调用异常: {error_message}")
            
            # 检查是否是配额限制错误
            quota_error_indicators = [
                "exceeds your plan's set usage limit",
                "usage limit",
                "rate limit",
                "quota exceeded",
                "exceeded your current quota",
                "too many requests"
            ]
            
            is_quota_error = any(indicator.lower() in error_message.lower() for indicator in quota_error_indicators)
            
            if is_quota_error:
                if self.tavily_key_index >= len(self.tavily_keys) - 1:
                    log.error(f"所有Tavily API密钥均已用完，无法切换。当前密钥索引: {self.tavily_key_index}")
                    return ""
                
                self.tavily_key_index += 1
                log.error(f"Tavily API配额限制，已切换到第{self.tavily_key_index + 1}个API密钥")
                self.client = TavilyClient(self.tavily_keys[self.tavily_key_index])
                return self.Tavily(search_text)  # 递归调用
            
            return ""