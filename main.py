# 热搜数据采集与AI分析系统
# 功能：从多个国家和平台获取热搜数据，使用AI进行分析和总结

from utils.news import News
from utils.aiSearch import AiSearch
from utils.chatGpt import ChatGpt
from utils.database import Database
from utils.Json import SaveJson
import utils.aiSearch as aiSearch
from utils.proxyManager import ProxyManager
import logging
import time
import random
import os

# 配置日志记录器
log= logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 定义需要采集热搜的国家和平台列表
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

def ai_report_hours():
    """每小时热搜采集与AI分析函数
    遍历所有任务配置，获取热搜数据并进行AI分析总结
    """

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
        log.info(f"AI 总结: {ai_res}")
        
        for item in hotres:
            title = item["title"]
            Tavily_result = item.get("ai_Tavily", "") or item.get("Tavily_result", "")
            save_hot_search(country, platform, title, Tavily_result)
        
        if ai_res:
            save_ai_report(country, platform, ai_res)
        else:
            log.error(f"{country}-{platform} AI 总结为空")
        
        if index != len(tasks) - 1:
            sleep_time = random.randint(25, 50)
            log.info(f"等待 {sleep_time} 秒后继续下一个任务")
            time.sleep(sleep_time)

def ai_report_days():
    """每日总结生成函数
    获取当天的热搜数据，生成每日AI总结报告
    """
    day_reports = SaveJson.get_day_report("中国", "weibo")
    if not day_reports:
        day_reports = db.get_day_reports("中国", "weibo")
    if day_reports:
        today_ai_res=ai.tellAI("每日总结", day_reports, "每日总结")
        save_today_report("中国", "weibo", today_ai_res)
        log.info(f"每日总结: {today_ai_res}")
        
    else:
        log.warning(f"从 JSON 文件获取到 {len(day_reports)} 条热搜，暂无数据")

def testProxy():
    """测试代理连接是否可用"""
    proxy_manager = ProxyManager()
    if proxy_manager.useProxy:
        log.info("代理测试成功，将使用代理")
    else:
        log.info("代理测试失败或未配置，将直连")

def save_ai_report(country, platform, ai_res):
    """保存AI分析报告到数据库和JSON文件"""
    db.save_ai_report(country, platform, ai_res)
    SaveJson.save_ai_report(country, platform, ai_res)

def save_today_report(country, platform, ai_res):
    """保存每日总结报告到数据库和JSON文件"""
    db.save_today_report(country, platform, ai_res)
    SaveJson.save_today_ai_report(country, platform, ai_res)

def save_hot_search(country, platform, title, Tavily_result):
    """保存单条热搜数据到数据库和JSON文件"""
    db.save_hot_search(country, platform, title, Tavily_result)
    SaveJson.save_hot_search(country, platform, title, Tavily_result)

def save_system_log(log_message):
    """保存系统日志到数据库和JSON文件"""
    db.save_system_log(log_message)
    SaveJson.save_system_log(log_message)

class SystemLogHandler(logging.Handler):
    """自定义日志处理器，将日志同时保存到数据库和JSON文件"""
    def emit(self, record):
        try:
            msg = f"[{record.levelname}] {record.getMessage()}"
            save_system_log(msg)
        except Exception:
            pass

def main():
    """主函数：执行每小时热搜采集，并在18:00后生成每日总结"""
    ai_report_hours()
    time_Hour=time.strftime("%H", time.localtime())
    if time_Hour>="18":
        log.info(f"当前时间 {time_Hour} 晚于 18:00，开始生成每日总结")
        ai_report_days()

if __name__ == '__main__':
    StartTime=time.time()
    log.info("---开始运行---")
    # 初始化
    news=News()
    ai=ChatGpt()
    ai.testAI()
    db=Database()
    SaveJson=SaveJson()
    # 日志处理
    sys_log_handler = SystemLogHandler(level=logging.INFO)
    logging.getLogger().addHandler(sys_log_handler)
    testProxy()
    main()
    log.info("---运行结束---")
    EndTime=time.time()
    log.info(f"运行耗时: {round((EndTime-StartTime)/60, 2)} 分钟")
