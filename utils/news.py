import logging
import requests
import fake_useragent
from bs4 import BeautifulSoup
from . import aiSearch as aiSearch
import os
from dotenv import load_dotenv
import json
import time

log = logging.getLogger(__name__)
load_dotenv()

class News:
    def __init__(self, title='', content='', source='', url='', pub_time=''):
        self.title = title
        self.content = content
        self.source = source
        self.url = url
        self.pub_time = pub_time
        self.AISearch=aiSearch.AiSearch()
        self.ua = fake_useragent.UserAgent()
        self.redditCookie=os.getenv("RedditCookie")
        
        self.platform_mapping = {
            ('中国', 'weibo'): 'weibo',
            ('中国', 'douyin'): 'douyin',
            ('美国', 'reddit'): 'reddit',
            ('日本', 'yahooJP'): 'yahooJP',
            ('全球', 'twitter'): 'twitterALL',
            ('阿尔及利亚', 'twitter'): 'twitterAlgeria',
            ('阿根廷', 'twitter'): 'twitterArgentina',
            ('澳大利亚', 'twitter'): 'twitterAustralia',
            ('奥地利', 'twitter'): 'twitterAustria',
            ('巴林', 'twitter'): 'twitterBahrain',
            ('白俄罗斯', 'twitter'): 'twitterBelarus',
            ('比利时', 'twitter'): 'twitterBelgium',
            ('巴西', 'twitter'): 'twitterBrazil',
            ('加拿大', 'twitter'): 'twitterCanada',
            ('智利', 'twitter'): 'twitterChile',
            ('哥伦比亚', 'twitter'): 'twitterColombia',
            ('丹麦', 'twitter'): 'twitterDenmark',
            ('多米尼加共和国', 'twitter'): 'twitterDominicanRepublic',
            ('厄瓜多尔', 'twitter'): 'twitterEcuador',
            ('埃及', 'twitter'): 'twitterEgypt',
            ('法国', 'twitter'): 'twitterFrance',
            ('德国', 'twitter'): 'twitterGermany',
            ('加纳', 'twitter'): 'twitterGhana',
            ('希腊', 'twitter'): 'twitterGreece',
            ('危地马拉', 'twitter'): 'twitterGuatemala',
            ('印度', 'twitter'): 'twitterIndia',
            ('印度尼西亚', 'twitter'): 'twitterIndonesia',
            ('爱尔兰', 'twitter'): 'twitterIreland',
            ('以色列', 'twitter'): 'twitterIsrael',
            ('意大利', 'twitter'): 'twitterItaly',
            ('日本', 'twitter'): 'twitterJapan',
            ('约旦', 'twitter'): 'twitterJordan',
            ('肯尼亚', 'twitter'): 'twitterKenya',
            ('韩国', 'twitter'): 'twitterKorea',
            ('科威特', 'twitter'): 'twitterKuwait',
            ('拉脱维亚', 'twitter'): 'twitterLatvia',
            ('黎巴嫩', 'twitter'): 'twitterLebanon',
            ('马来西亚', 'twitter'): 'twitterMalaysia',
            ('墨西哥', 'twitter'): 'twitterMexico',
            ('荷兰', 'twitter'): 'twitterNetherlands',
            ('新西兰', 'twitter'): 'twitterNewZealand',
            ('尼日利亚', 'twitter'): 'twitterNigeria',
            ('挪威', 'twitter'): 'twitterNorway',
            ('阿曼', 'twitter'): 'twitterOman',
            ('巴基斯坦', 'twitter'): 'twitterPakistan',
            ('巴拿马', 'twitter'): 'twitterPanama',
            ('秘鲁', 'twitter'): 'twitterPeru',
            ('菲律宾', 'twitter'): 'twitterPhilippines',
            ('波兰', 'twitter'): 'twitterPoland',
            ('葡萄牙', 'twitter'): 'twitterPortugal',
            ('波多黎各', 'twitter'): 'twitterPuertoRico',
            ('卡塔尔', 'twitter'): 'twitterQatar',
            ('俄罗斯', 'twitter'): 'twitterRussia',
            ('沙特阿拉伯', 'twitter'): 'twitterSaudiArabia',
            ('新加坡', 'twitter'): 'twitterSingapore',
            ('南非', 'twitter'): 'twitterSouthAfrica',
            ('西班牙', 'twitter'): 'twitterSpain',
            ('瑞典', 'twitter'): 'twitterSweden',
            ('瑞士', 'twitter'): 'twitterSwitzerland',
            ('泰国', 'twitter'): 'twitterThailand',
            ('土耳其', 'twitter'): 'twitterTurkey',
            ('乌克兰', 'twitter'): 'twitterUkraine',
            ('阿联酋', 'twitter'): 'twitterUnitedArabEmirates',
            ('英国', 'twitter'): 'twitterUnitedKingdom',
            ('美国', 'twitter'): 'twitterUnitedStates',
            ('委内瑞拉', 'twitter'): 'twitterVenezuela',
            ('越南', 'twitter'): 'twitterVietnam'
        }
    
    def get_hot_search(self, country, platform):
        method_name = self.platform_mapping.get((country, platform))
        if not method_name:
            log.error(f"不支持的国家和平台组合: {country}-{platform}")
            return None
        
        method = getattr(self, method_name, None)
        if not method:
            log.error(f"方法不存在: {method_name}")
            return None
        
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                result = method()
                if result is not None:
                    return result
                log.warning(f"第{attempt + 1}次获取热搜返回空结果，{retry_delay}秒后重试...")
                time.sleep(retry_delay)
            except Exception as e:
                log.error(f"获取热搜失败 {country}-{platform} (第{attempt + 1}次尝试): {e}")
                if attempt < max_retries - 1:
                    log.warning(f"{retry_delay}秒后重试...")
                    time.sleep(retry_delay)
                    continue
                return None
        
        log.error(f"获取热搜失败 {country}-{platform}，已重试{max_retries}次")
        return None
    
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
            TavilyNum = int(len(weibo_data) / 2)
            # 遍历微博数据
            for item in weibo_data:
                Tavily_result = ""
                index=item['index']
                title=item['title']
                url=item['url'] # 需要登录才能查看
                hot_value=item['hot_value']
                log.info(f"正在获取第 {index}/{len(weibo_data)} 条微博热搜")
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
            TavilyNum = int(len(douyin_data) / 2)
            # 遍历抖音数据
            for item in douyin_data:
                Tavily_result = ""
                index=item['index']
                title=item['title']
                url=item['url'] # 需要登录才能查看
                hot_value=item['hot_value']
                log.info(f"正在获取第 {index}/{len(douyin_data)} 条抖音热搜")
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
            reddit_num = int(len(reddit_data) / 2)
            for index,item in enumerate(reddit_data):
                post_data=item['data']
                title=post_data['title']
                url=post_data['url']
                score=post_data['score']
                author=post_data['author']
                log.info(f"正在获取第 {index}/{len(reddit_data)} 条reddit的热搜")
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
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                            "(KHTML, like Gecko) Chrome/145.0 Safari/537.36"
            }
            resp = requests.get(url, headers=headers, timeout=10)
            resp.raise_for_status()

            # 提取 __NEXT_DATA__ JSON
            soup = BeautifulSoup(resp.text, "html.parser")
            script = soup.find("script", id="__NEXT_DATA__")
            if not script:
                return []

            data = json.loads(script.string)

            # 最大兼容取路径
            pageData = data.get("props", {}).get("pageProps", {}).get("pageData", {})
            buzzTrend = pageData.get("buzzTrend", {})
            items = buzzTrend.get("items", [])

            # 如果为空，返回空列表，不报错
            trend_list = []
            reddit_num=int(len(items)/2)
            for index,item in enumerate(items):
                log.info(f"正在获取第 {index}/{len(items)} 条yahooJP的热搜")
                tittle = item.get("query") or item.get("title", "")
                if(index <= reddit_num):
                    log.info(f"正在使用Tavily搜索总结")
                    Tavily_result=self.AISearch.Tavily(search_text=f"{tittle}")
                trend_list.append({
                    "rank": item.get("rank", 0), # 热搜排名
                    "title": tittle, # 热搜标题
                    "tweetCount": item.get("tweetCount", 0), # 热搜热度
                    "url": "https://search.yahoo.co.jp" + item.get("url", ""), # 热搜链接
                    "rankUp": item.get("rankUp", 0), # 热搜排名变化
                    "rankDiff": item.get("rankDiff", 0), # 热搜排名变化值
                    "childBuzz": item.get("childBuzz", []), # 子热搜
                    "genre": item.get("genre", ""), # 热搜类型
                    "Tavily_result": Tavily_result or ""
                })
            return trend_list

        except Exception as e:
            log.error(f"ERROR: {e}")
            return [] 
    
    def _getdaytrends(self,area,name):
        url=f"https://getdaytrends.com/{area}/"
        if area=='all':
            url="https://getdaytrends.com/"
        header={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                            "(KHTML, like Gecko) Chrome/145.0 Safari/537.36"
        }
        resp = requests.get(url, headers=header, timeout=10)
        resp=resp.text
        soup = BeautifulSoup(resp, "html.parser")
        tableItems = soup.find("table", class_="table-hover")
        items = tableItems.find_all("a")
        trend_list = []
        for index,item in enumerate(items):
            log.info(f"正在获取第 {index}/{len(items)} 条twitter - {name} 的热搜")
            tittle=item.text.strip()
            # 链接没用
            # link=item['href']
            log.info(f"正在进行AI总结")
            Tavily_result=self.AISearch.Tavily(search_text=f"{tittle}")
            trend_list.append({
                "rank": index+1,
                "title": tittle,
                "Tavily_result": Tavily_result or ""
            })
        return trend_list
    
    def twitterALL(self):
        return self._getdaytrends("all","全球")
    
    def twitterAlgeria(self):
        return self._getdaytrends("algeria","阿尔及利亚")
    
    def twitterArgentina(self):
        return self._getdaytrends("argentina","阿根廷")
    
    def twitterAustralia(self):
        return self._getdaytrends("australia","澳大利亚")
    
    def twitterAustria(self):
        return self._getdaytrends("austria","奥地利")
    
    def twitterBahrain(self):
        return self._getdaytrends("bahrain","巴林")
    
    def twitterBelarus(self):
        return self._getdaytrends("belarus","白俄罗斯")
    
    def twitterBelgium(self):
        return self._getdaytrends("belgium","比利时")
    
    def twitterBrazil(self):
        return self._getdaytrends("brazil","巴西")
    
    def twitterCanada(self):
        return self._getdaytrends("canada","加拿大")
    
    def twitterChile(self):
        return self._getdaytrends("chile","智利")
    
    def twitterColombia(self):
        return self._getdaytrends("colombia","哥伦比亚")
    
    def twitterDenmark(self):
        return self._getdaytrends("denmark","丹麦")
    
    def twitterDominicanRepublic(self):
        return self._getdaytrends("dominican-republic","多米尼加共和国")
    
    def twitterEcuador(self):
        return self._getdaytrends("ecuador","厄瓜多尔")
    
    def twitterEgypt(self):
        return self._getdaytrends("egypt","埃及")
    
    def twitterFrance(self):
        return self._getdaytrends("france","法国")
    
    def twitterGermany(self):
        return self._getdaytrends("germany","德国")
    
    def twitterGhana(self):
        return self._getdaytrends("ghana","加纳")
    
    def twitterGreece(self):
        return self._getdaytrends("greece","希腊")
    
    def twitterGuatemala(self):
        return self._getdaytrends("guatemala","危地马拉")
    
    def twitterIndia(self):
        return self._getdaytrends("india","印度")
    
    def twitterIndonesia(self):
        return self._getdaytrends("indonesia","印度尼西亚")
    
    def twitterIreland(self):
        return self._getdaytrends("ireland","爱尔兰")
    
    def twitterIsrael(self):
        return self._getdaytrends("israel","以色列")
    
    def twitterItaly(self):
        return self._getdaytrends("italy","意大利")
    
    def twitterJapan(self):
        return self._getdaytrends("japan","日本")
    
    def twitterJordan(self):
        return self._getdaytrends("jordan","约旦")
    
    def twitterKenya(self):
        return self._getdaytrends("kenya","肯尼亚")
    
    def twitterKorea(self):
        return self._getdaytrends("korea","韩国")
    
    def twitterKuwait(self):
        return self._getdaytrends("kuwait","科威特")
    
    def twitterLatvia(self):
        return self._getdaytrends("latvia","拉脱维亚")
    
    def twitterLebanon(self):
        return self._getdaytrends("lebanon","黎巴嫩")
    
    def twitterMalaysia(self):
        return self._getdaytrends("malaysia","马来西亚")
    
    def twitterMexico(self):
        return self._getdaytrends("mexico","墨西哥")
    
    def twitterNetherlands(self):
        return self._getdaytrends("netherlands","荷兰")
    
    def twitterNewZealand(self):
        return self._getdaytrends("new-zealand","新西兰")
    
    def twitterNigeria(self):
        return self._getdaytrends("nigeria","尼日利亚")
    
    def twitterNorway(self):
        return self._getdaytrends("norway","挪威")
    
    def twitterOman(self):
        return self._getdaytrends("oman","阿曼")
    
    def twitterPakistan(self):
        return self._getdaytrends("pakistan","巴基斯坦")
    
    def twitterPanama(self):
        return self._getdaytrends("panama","巴拿马")
    
    def twitterPeru(self):
        return self._getdaytrends("peru","秘鲁")
    
    def twitterPhilippines(self):
        return self._getdaytrends("philippines","菲律宾")
    
    def twitterPoland(self):
        return self._getdaytrends("poland","波兰")
    
    def twitterPortugal(self):
        return self._getdaytrends("portugal","葡萄牙")
    
    def twitterPuertoRico(self):
        return self._getdaytrends("puerto-rico","波多黎各")
    
    def twitterQatar(self):
        return self._getdaytrends("qatar","卡塔尔")
    
    def twitterRussia(self):
        return self._getdaytrends("russia","俄罗斯")
    
    def twitterSaudiArabia(self):
        return self._getdaytrends("saudi-arabia","沙特阿拉伯")
    
    def twitterSingapore(self):
        return self._getdaytrends("singapore","新加坡")
    
    def twitterSouthAfrica(self):
        return self._getdaytrends("south-africa","南非")
    
    def twitterSpain(self):
        return self._getdaytrends("spain","西班牙")
    
    def twitterSweden(self):
        return self._getdaytrends("sweden","瑞典")
    
    def twitterSwitzerland(self):
        return self._getdaytrends("switzerland","瑞士")
    
    def twitterThailand(self):
        return self._getdaytrends("thailand","泰国")
    
    def twitterTurkey(self):
        return self._getdaytrends("turkey","土耳其")
    
    def twitterUkraine(self):
        return self._getdaytrends("ukraine","乌克兰")
    
    def twitterUnitedArabEmirates(self):
        return self._getdaytrends("united-arab-emirates","阿联酋")
    
    def twitterUnitedKingdom(self):
        return self._getdaytrends("united-kingdom","英国")
    
    def twitterUnitedStates(self):
        return self._getdaytrends("united-states","美国")
    
    def twitterVenezuela(self):
        return self._getdaytrends("venezuela","委内瑞拉")
    
    def twitterVietnam(self):
        return self._getdaytrends("vietnam","越南")
    