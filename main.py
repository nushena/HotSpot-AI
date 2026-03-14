from utils.news import News
from utils.aiSearch import AiSearch
from utils.chatGpt import ChatGpt
from utils.database import Database
from utils.Json import SaveJson
import utils.aiSearch as aiSearch
import logging
import time
import random

log= logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    tasks=[
        {"country": "中国", "platform": "weibo"},
        {"country": "中国", "platform": "douyin"},
        {"country": "美国", "platform": "reddit"},
        {"country": "日本", "platform": "yahooJP"},
        {"country": "全球", "platform": "twitter"},
        {"country": "阿尔及利亚", "platform": "twitter"},
        {"country": "阿根廷", "platform": "twitter"},
        {"country": "澳大利亚", "platform": "twitter"},
        {"country": "奥地利", "platform": "twitter"},
        {"country": "巴林", "platform": "twitter"},
        {"country": "白俄罗斯", "platform": "twitter"},
        {"country": "比利时", "platform": "twitter"},
        {"country": "巴西", "platform": "twitter"},
        {"country": "加拿大", "platform": "twitter"},
        {"country": "智利", "platform": "twitter"},
        {"country": "哥伦比亚", "platform": "twitter"},
        {"country": "丹麦", "platform": "twitter"},
        {"country": "多米尼加共和国", "platform": "twitter"},
        {"country": "厄瓜多尔", "platform": "twitter"},
        {"country": "埃及", "platform": "twitter"},
        {"country": "法国", "platform": "twitter"},
        {"country": "德国", "platform": "twitter"},
        {"country": "加纳", "platform": "twitter"},
        {"country": "希腊", "platform": "twitter"},
        {"country": "危地马拉", "platform": "twitter"},
        {"country": "印度", "platform": "twitter"},
        {"country": "印度尼西亚", "platform": "twitter"},
        {"country": "爱尔兰", "platform": "twitter"},
        {"country": "以色列", "platform": "twitter"},
        {"country": "意大利", "platform": "twitter"},
        {"country": "日本", "platform": "twitter"},
        {"country": "约旦", "platform": "twitter"},
        {"country": "肯尼亚", "platform": "twitter"},
        {"country": "韩国", "platform": "twitter"},
        {"country": "科威特", "platform": "twitter"},
        {"country": "拉脱维亚", "platform": "twitter"},
        {"country": "黎巴嫩", "platform": "twitter"},
        {"country": "马来西亚", "platform": "twitter"},
        {"country": "墨西哥", "platform": "twitter"},
        {"country": "荷兰", "platform": "twitter"},
        {"country": "新西兰", "platform": "twitter"},
        {"country": "尼日利亚", "platform": "twitter"},
        {"country": "挪威", "platform": "twitter"},
        {"country": "阿曼", "platform": "twitter"},
        {"country": "巴基斯坦", "platform": "twitter"},
        {"country": "巴拿马", "platform": "twitter"},
        {"country": "秘鲁", "platform": "twitter"},
        {"country": "菲律宾", "platform": "twitter"},
        {"country": "波兰", "platform": "twitter"},
        {"country": "葡萄牙", "platform": "twitter"},
        {"country": "波多黎各", "platform": "twitter"},
        {"country": "卡塔尔", "platform": "twitter"},
        {"country": "俄罗斯", "platform": "twitter"},
        {"country": "沙特阿拉伯", "platform": "twitter"},
        {"country": "新加坡", "platform": "twitter"},
        {"country": "南非", "platform": "twitter"},
        {"country": "西班牙", "platform": "twitter"},
        {"country": "瑞典", "platform": "twitter"},
        {"country": "瑞士", "platform": "twitter"},
        {"country": "泰国", "platform": "twitter"},
        {"country": "土耳其", "platform": "twitter"},
        {"country": "乌克兰", "platform": "twitter"},
        {"country": "阿联酋", "platform": "twitter"},
        {"country": "英国", "platform": "twitter"},
        {"country": "美国", "platform": "twitter"},
        {"country": "委内瑞拉", "platform": "twitter"},
        {"country": "越南", "platform": "twitter"}
    ]
    for index, task in enumerate(tasks):
        country = task["country"]
        platform = task["platform"]
        log.info(f"正在获取 {country}-{platform} 的热搜")
        
        hotres = news.get_hot_search(country, platform)
        
        if not hotres:
            log.error(f"{country}-{platform} 获取热搜失败或为空")
            continue
        
        log.info(f"获取到 {len(hotres)} 条热搜")
        
        ai_res = ai.tellAI(platform, hotres)
        print(ai_res)
        
        for item in hotres:
            title = item["title"]
            Tavily_result = item.get("ai_Tavily", "") or item.get("Tavily_result", "")
            db.save_hot_search(country, platform, title, Tavily_result)
            SaveJson.save_hot_search(country, platform, title, Tavily_result)
        
        if ai_res:
            db.save_ai_report(country, platform, ai_res)
            SaveJson.save_ai_report(country, platform, ai_res)
        else:
            log.error(f"{country}-{platform} AI 总结为空")
        
        if index != len(tasks) - 1:
            sleep_time = random.randint(25, 50)
            log.info(f"等待 {sleep_time} 秒后继续下一个任务")
            time.sleep(sleep_time)

if __name__ == '__main__':
    log.info("---开始运行---")
    news=News()
    ai=ChatGpt()
    ai.testAI()
    db=Database()
    SaveJson=SaveJson()
    main()
    log.info("---运行结束---")
