import logging
import requests
import fake_useragent
from bs4 import BeautifulSoup
from . import aiSearch as aiSearch
import os
from dotenv import load_dotenv

log = logging.getLogger(__name__)
load_dotenv()

class News:
    def __init__(self, title='', content='', source='', url='', pub_time=''):
        self.title = title
        self.content = content
        self.source = source
        self.url = url
        self.pub_time = pub_time
        # 初始化 Tavily 搜索
        self.AISearch=aiSearch.AiSearch()
        # 初始化UA fake_useragent
        self.ua = fake_useragent.UserAgent()
        
        self.redditCookie=os.getenv("RedditCookie")
    
    def nsRequest(self, url, method='GET', params=None, headers=None):
        
        # headers=headers
        if method == 'GET':
            request = requests.get(url, params=params, headers=headers)
        elif method == 'POST':
            request = requests.post(url, params=params, headers=headers)
        else:
            log.error(f"不支持的请求方式: {method}")
            return None
        
        if request.status_code == 200:
            return request
        else:
            return None
    
    def weibo(self):
        try:
            ApiUrl1 = 'https://uapis.cn/api/v1/misc/hotboard'
            headers={
                "cache-control": "max-age=0",
                "content-encoding": "gzip",
                "content-type": "application/json; charset=utf-8",
                "date": "Tue, 03 Mar 2026 10:12:34 GMT",
                "eo-cache-status": "MISS",
                "eo-log-uuid": "10694793649728835646",
                "nel": "{\"success_fraction\":0.1,\"report_to\":\"eo-nel\",\"max_age\":604800}",
                "report-to": "{\"endpoints\":[{\"url\":\"https://nel.teo-rum.com/eo-cgi/nel\"}],\"group\":\"eo-nel\",\"max_age\":604800}",
                "server": "nginx",
                "strict-transport-security": "max-age=16070400;preload",
                "vary": "Accept-Encoding",
                "x-cache-status": "HIT",
                "x-powered-by": "UapiPro-Cache"
            }
            parms={
                "type": "weibo",
            }
            response=self.nsRequest(ApiUrl1, method='GET', params=parms, headers=headers)
            weibo_response=response.json()
            weibo_update_time=weibo_response['update_time']
            weibo_data=weibo_response['list']
            # log.debug(weibo_update_time)
            # log.debug(weibo_data)
            weibo_list=[]
            # 遍历微博数据
            for item in weibo_data:
                Tavily_result = ""
                index=item['index']
                title=item['title']
                url=item['url'] # 需要登录才能查看
                hot_value=item['hot_value']
                TavilyNum = int(len(weibo_data) / 2)
                log.info(f"正在获取第 {index}/{TavilyNum} 条微博热搜")
                if index <= TavilyNum:
                    log.info("正在使用Tavily搜索总结")
                    Tavily_result=self.AISearch.Tavily(search_text=title)
                weibo_item = {
                    'index': index,
                    'update_time': weibo_update_time,
                    'title': title,
                    'url': url,
                    'hot_value': hot_value,
                    "ai_Tavily": Tavily_result,
                }
                weibo_list.append(weibo_item)
                # log.debug(weibo_item)
                if index == 5:
                    return weibo_list
            log.info(f"获取到{len(weibo_list)}条微博热搜")
            return weibo_list
        except Exception as e:
            log.error(e)
            return None

    def douyin(self):
        try:
            ApiUrl1 = 'https://uapis.cn/api/v1/misc/hotboard'
            headers={
                "cache-control": "max-age=0",
                "content-encoding": "gzip",
                "content-type": "application/json; charset=utf-8",
                "date": "Tue, 03 Mar 2026 10:12:34 GMT",
                "eo-cache-status": "MISS",
                "eo-log-uuid": "10694793649728835646",
                "nel": "{\"success_fraction\":0.1,\"report_to\":\"eo-nel\",\"max_age\":604800}",
                "report-to": "{\"endpoints\":[{\"url\":\"https://nel.teo-rum.com/eo-cgi/nel\"}],\"group\":\"eo-nel\",\"max_age\":604800}",
                "server": "nginx",
                "strict-transport-security": "max-age=16070400;preload",
                "vary": "Accept-Encoding",
                "x-cache-status": "HIT",
                "x-powered-by": "UapiPro-Cache"
            }
            parms={
                "type": "douyin",
            }
            response=self.nsRequest(ApiUrl1, method='GET', params=parms, headers=headers)
            douyin_response=response.json()
            douyin_update_time=douyin_response['update_time']
            douyin_data=douyin_response['list']
            # log.debug(douyin_data)
            douyin_list=[]
            # 遍历抖音数据
            for item in douyin_data:
                Tavily_result = ""
                index=item['index']
                title=item['title']
                url=item['url'] # 需要登录才能查看
                hot_value=item['hot_value']
                TavilyNum = int(len(douyin_data) / 2)
                log.info(f"正在获取第 {index}/{TavilyNum} 条抖音热搜")
                if index <= TavilyNum:
                    log.info("正在使用Tavily搜索总结")
                    Tavily_result=self.AISearch.Tavily(search_text=title)
                douyin_item = {
                    'index': index,
                    'update_time': douyin_update_time,
                    'title': title,
                    'url': url,
                    'hot_value': hot_value,
                    "ai_Tavily": Tavily_result,
                }
                douyin_list.append(douyin_item)
                # log.debug(douyin_item)
                # if index == 5:
                #     return douyin_list
            log.info(f"获取到{len(douyin_list)}条抖音热搜")
            return douyin_list
        except Exception as e:
            log.error(e)
            return None

    def reddit(self):
        try:
            ApiUrl1 = 'https://www.reddit.com/r/all/hot.json'
            headers={
                "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "accept-encoding": "gzip, deflate, br, zstd",
                "accept-language": "zh-CN,zh;q=0.9",
                "cache-control": "no-cache",
                "cookie": self.redditCookie,
                "pragma": "no-cache",
                "priority": "u=0, i",
                "sec-ch-ua": "\"Not:A-Brand\";v=\"99\", \"Google Chrome\";v=\"145\", \"Chromium\";v=\"145\"",
                "sec-ch-ua-mobile": "?0",
                "sec-ch-ua-platform": "\"Windows\"",
                "sec-fetch-dest": "document",
                "sec-fetch-mode": "navigate",
                "sec-fetch-site": "none",
                "sec-fetch-user": "?1",
                "upgrade-insecure-requests": "1",
                "user-agent": self.ua.chrome,
            }
            request=requests.get(ApiUrl1, headers=headers,proxies={"http":"127.0.0.1:7890"})
            reddit_response=request.json()
            
            reddit_list=[]
            
            reddit_data=reddit_response['data']['children']
            for index,item in enumerate(reddit_data):
                post_data=item['data']
                title=post_data['title']
                url=post_data['url']
                score=post_data['score']
                author=post_data['author']
                reddit_num = int(len(reddit_data) / 2)
                log.info(f"正在获取第 {index}/{reddit_num} 条reddit的热搜")
                if(index <= reddit_num):
                    log.info(f"正在使用Tavily搜索总结")
                    Tavily_result=self.AISearch.Tavily(search_text=f"{title}-{author}")
                reddit_item={
                    'title': title,
                    'url': url,
                    'score': score,
                    'author': author,
                    'Tavily_result': Tavily_result
                }
                reddit_list.append(reddit_item)
            
            log.info(f"获取到{len(reddit_list)}条Reddit热门帖子")
            return reddit_list
        except Exception as e:
            log.error(e)
            return None

    def yahooJP(self):
        try:
            url="https://search.yahoo.co.jp/realtime"
            header={
                "accept":"text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                "accept-encoding":"gzip, deflate, br, zstd",
                "accept-language":"zh-CN,zh;q=0.9",
                "cache-control":"no-cache",
                "user-agent": self.ua.chrome
            }
            res = self.nsRequest(url,method="GET",headers=header)
            
            
        except Exception as e:
            log.error(e)
            return None
