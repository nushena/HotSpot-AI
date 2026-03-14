from tavily import TavilyClient
import os
from dotenv import load_dotenv
import logging
import time

log = logging.getLogger(__name__)

class AiSearch:
    def __init__(self):
        load_dotenv()
        self.tavily_key_index = 0
        self.tavily_keys = []
        
        key_file = os.getenv("TavilyKeyFile", "TavilyKey.txt")
        
        if os.path.exists(key_file):
            try:
                with open(key_file, "r", encoding="utf-8") as f:
                    for line in f:
                        key = line.strip()
                        if key:
                            self.tavily_keys.append(key)
            except Exception as e:
                log.error(f"读取 Tavily 密钥文件失败: {e}")
        
        if not self.tavily_keys:
            log.error(f"未找到任何 Tavily API 密钥，请检查 {key_file} 文件")
            self.client = None
        else:
            self.client = TavilyClient(self.tavily_keys[self.tavily_key_index])
            log.info(f"已加载 {len(self.tavily_keys)} 个 Tavily API 密钥")

    def Tavily(self, search_text):
        if not self.client:
            log.error("Tavily客户端未初始化，无法进行搜索")
            return ""
        
        search_text_clear = f"请总结此词条内容:{search_text}"
        max_retries = 3
        retry_delay = 2
        
        # 错误特征词统一管理
        quota_error_indicators = [
            "usage limit", "rate limit", "quota", 
            "too many requests", "exceed"
        ]

        # 外层循环：负责遍历所有剩余的 API Key
        # 最多循环次数等于剩余可用的 Key 数量
        for _ in range(len(self.tavily_keys) - self.tavily_key_index):
            
            # 内层循环：负责当前 Key 的网络重试
            for attempt in range(max_retries):
                try:
                    search_response = self.client.search(
                        query=search_text_clear,
                        include_answer="advanced",
                        search_depth="advanced"
                    )
                    
                    search_answer = search_response.get('answer', '')
                    
                    # 检查返回值中是否以文本形式返回了配额错误
                    has_quota_error = any(ind in search_answer.lower() for ind in quota_error_indicators)
                    if has_quota_error:
                        raise Exception(f"API返回配额限制信息: {search_answer}")
                        
                    return search_answer # 成功获取结果，直接返回

                except Exception as e:
                    error_msg = str(e).lower()
                    is_quota_error = any(ind in error_msg for ind in quota_error_indicators)
                    
                    log.warning(f"Tavily API调用异常 (第 {self.tavily_key_index + 1} 个Key, 尝试:{attempt + 1}): {e}")

                    # 如果是额度问题，立即跳出内层循环，去外层切换 Key
                    if is_quota_error:
                        log.warning("检测到配额或频率限制，准备切换下一个 API Key...")
                        break 
                    
                    # 如果是普通网络错误，进行重试
                    if attempt < max_retries - 1:
                        time.sleep(retry_delay)
                        continue
                    else:
                        log.error("常规网络错误重试次数耗尽。")
                        return "" # 纯网络问题多次失败，直接退出

            # 如果内层由于 break 退出（说明遇到了配额问题），执行 Key 切换逻辑
            if self.tavily_key_index < len(self.tavily_keys) - 1:
                self.tavily_key_index += 1
                self.client = TavilyClient(self.tavily_keys[self.tavily_key_index])
                log.info(f"已成功切换到第 {self.tavily_key_index + 1} 个 API Key，准备重试当前搜索任务...")
            else:
                log.error(f"所有 {len(self.tavily_keys)} 个 Tavily API 密钥均已耗尽。")
                return ""

        return ""