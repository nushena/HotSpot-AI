import requests
import os
from dotenv import load_dotenv
import logging

log = logging.getLogger(__name__)

class ProxyManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ProxyManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        load_dotenv()
        self.proxyUrl = os.getenv("proxyUrl", "")
        if self.proxyUrl and not self.proxyUrl.startswith(("http://", "https://")):
            self.proxyUrl = "http://" + self.proxyUrl
        self.useProxy = False
        
        if self.proxyUrl:
            self.useProxy = self._testProxy()
        
        self._initialized = True
    
    def _get_ip(self, proxies=None):
        """尝试多个 IP 查询服务，返回出口 IP，全部失败返回 None"""
        ip_services = [
            "https://api.ipify.org",
            "https://ifconfig.me/ip",
            "https://icanhazip.com",
            "https://checkip.amazonaws.com",
        ]
        for url in ip_services:
            try:
                resp = requests.get(url, proxies=proxies, timeout=8)
                ip = resp.text.strip()
                if ip:
                    return ip
            except Exception as e:
                log.debug(f"IP查询服务 {url} 失败: {e}")
                continue
        return None

    def _testProxy(self):
        direct_ip = self._get_ip()
        if direct_ip is None:
            log.info("直连获取 IP 失败（所有服务均不可达），跳过代理检测，默认不使用代理")
            return False

        proxies = {"http": self.proxyUrl, "https": self.proxyUrl}
        log.info(f"开始测试代理: {self.proxyUrl}")
        try:
            proxy_ip = self._get_ip(proxies=proxies)
        except requests.exceptions.ProxyError as e:
            log.info(f"代理连接失败: {e}")
            return False
        except requests.exceptions.ConnectTimeout as e:
            log.info(f"代理连接超时: {e}")
            return False
        except Exception as e:
            log.info(f"代理测试异常: {e}")
            return False

        if proxy_ip is None:
            log.info("通过代理获取 IP 失败，将不启用代理")
            return False

        if proxy_ip != direct_ip:
            log.info(f"代理验证通过，出口 IP 已变更: {direct_ip} → {proxy_ip}")
            return True
        else:
            log.info(f"代理未改变出口 IP ({proxy_ip})，可能处于直连模式，将不启用代理")
            return False
    
    def get_proxies(self):
        if self.useProxy and self.proxyUrl:
            return {
                "http": self.proxyUrl,
                "https": self.proxyUrl
            }
        return None
    
    def make_request(self, url, method='GET', headers=None, proxies=None, json_data=None, params=None, timeout=30):
        if proxies == "local":
            proxies = None
        elif proxies is None:
            proxies = self.get_proxies()

        if method == 'POST':
            response = requests.post(url, headers=headers, json=json_data, proxies=proxies, timeout=timeout)
        elif method == 'GET':
            response = requests.get(url, headers=headers, params=params, proxies=proxies, timeout=timeout)
        else:
            log.error(f"不支持的请求方式: {method}")
            return None

        return response

    def make_ai_request(self, url, headers, json_data, use_proxy=True, timeout=30):
        """
        AI 模型专用 POST 请求。
        use_proxy=True  → 走代理（如果代理可用）
        use_proxy=False → 强制直连（不走代理）
        """
        proxies = self.get_proxies() if use_proxy else None
        return requests.post(url, headers=headers, json=json_data, proxies=proxies, timeout=timeout)