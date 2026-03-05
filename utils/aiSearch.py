from tavily import TavilyClient
import os
from dotenv import load_dotenv
import ast
import logging

log = logging.getLogger(__name__)

class AiSearch:
    def __init__(self):
        load_dotenv()
        self.tavily_keys = [
            os.getenv("TavilyKey1"),
            os.getenv("TavilyKey2"),
        ]
        self.client = TavilyClient(self.tavily_keys[0])
        

    def Tavily(self, search_text):
        search_text_clear=f"请总结此词条内容:{search_text}"
        search_response = self.client.search(
            query=search_text_clear,
            include_answer="advanced",
            search_depth="advanced"
        )
        # log.debug(search_response)

        # 搜索到的答案
        search_answer=search_response['answer']
        # log.debug(search_answer)

        # 搜索到的网页
        # search_answer=search_response['results']
        # for item in search_answer:
        #     log.debug(item['title'], item['url'], item['content'])


        return search_answer