from utils.news import News
from utils.aiSearch import AiSearch
from utils.chatGpt import ChatGpt
import logging

log= logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

if __name__ == '__main__':
    news=News()
    newRes=news.reddit()
    # print(newRes)
    ai=ChatGpt()
    # res=ai.zhipu(res)
    # print(res)
    res=ai.gemini('reddit',newRes)
    # log.info(res)
