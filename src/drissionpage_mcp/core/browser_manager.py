# -*- coding: utf-8 -*-
"""浏览器管理模块

负责浏览器的启动、连接、标签页管理等核心功能。
"""

import os
import asyncio
import concurrent.futures
from typing import Dict, Any, Optional
from DrissionPage import Chromium, ChromiumOptions

# 默认超时配置（秒）
DEFAULT_CONNECT_TIMEOUT = 30
DEFAULT_OPERATION_TIMEOUT = 15


class BrowserManager:
    """浏览器管理器
    
    负责浏览器实例的创建、配置和管理。
    """
    
    def __init__(self):
        self.browser: Optional[Chromium] = None
        self.current_tab = None
        self._setup_chrome_path()
    
    def connect_or_open_browser(self, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """打开或接管已打开的浏览器
        
        Args:
            config: 浏览器配置字典，可选键包括：
                - debug_port: 调试端口（默认9222）
                - browser_path: 浏览器路径
                - headless: 无头模式
                - incognito: 无痕/隐私模式
                - user_data_dir: 用户数据目录
            
        Returns:
            dict: 浏览器信息
        """
        if config is None:
            config = {'debug_port': 9222}
            
        try:
            co = ChromiumOptions()
            
            # 设置连接超时，避免无限等待
            co.set_timeouts(base=15, page_load=30, script=15)
            
            if config.get("debug_port"):
                co.set_local_port(config["debug_port"])
            if config.get("browser_path"):
                co.set_browser_path(config["browser_path"])
            if config.get("headless", False):
                co.headless(True)
            if config.get("incognito", False):
                co.set_argument("--incognito")
            if config.get("user_data_dir"):
                co.set_user_data_path(config["user_data_dir"])
            
            # 添加稳定性参数
            co.set_argument("--no-first-run")
            co.set_argument("--no-default-browser-check")
            co.set_argument("--disable-popup-blocking")

            self.browser = Chromium(co)
            
            if not self.browser:
                raise Exception("浏览器连接失败")
                
            self.current_tab = self.browser.latest_tab
            
            if not self.current_tab:
                raise Exception("无法获取浏览器标签页")

            return {
                "browser_address": co.address,
                "latest_tab_title": self.current_tab.title,
                "latest_tab_id": self.current_tab.tab_id,
            }
        except Exception as e:
            self.browser = None
            self.current_tab = None
            raise Exception(f"浏览器连接失败: {str(e)}")
    
    def _setup_chrome_path(self):
        """自动配置Chrome路径"""
        # 系统安装的Chrome路径
        chrome_paths = [
            r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
            r'C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe'.format(os.getenv('USERNAME', '')),
            # Edge作为备选
            r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
            r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
        ]
        
        for path in chrome_paths:
            if os.path.exists(path):
                try:
                    ChromiumOptions().set_browser_path(path).save()
                    return
                except Exception:
                    continue
        
        # 合并路径列表，便携版优先
        all_paths = portable_chrome_paths + system_chrome_paths
        
        for path in all_paths:
            if os.path.exists(path):
                try:
                    ChromiumOptions().set_browser_path(path).save()
                    print(f"已配置浏览器路径: {path}")
                    if path in portable_chrome_paths:
                        print("✅ 使用项目内置便携版Chrome")
                    return
                except Exception as e:
                    continue
        
        print("⚠️ 未找到Chrome或Edge浏览器")
        print("请下载便携版Chrome到 browsers/chrome-portable/ 目录")
        print("或安装系统版Chrome浏览器")
    
    async def new_tab(self, url: str) -> Dict[str, Any]:
        """打开新标签页并访问指定网址
        
        Args:
            url: 要访问的网址
            
        Returns:
            dict: 标签页信息
        """
        if not self.browser:
            self.connect_or_open_browser()
            
        tab = self.browser.new_tab(url)
        self.current_tab = tab
        
        return {
            "title": tab.title,
            "tab_id": tab.tab_id,
            "url": tab.url
        }
    
    async def get(self, url: str) -> Dict[str, Any]:
        """在当前标签页打开网址
        
        Args:
            url: 要访问的网址
            
        Returns:
            dict: 标签页信息
        """
        if not self.browser:
            self.connect_or_open_browser()
            
        self.current_tab = self.browser.latest_tab
        self.current_tab.get(url)
        
        return {
            "title": self.current_tab.title,
            "tab_id": self.current_tab.tab_id,
            "url": self.current_tab.url
        }
    
    def wait(self, seconds: int) -> str:
        """等待指定秒数
        
        Args:
            seconds: 等待秒数
            
        Returns:
            str: 等待结果信息
        """
        if not self.browser:
            return "请先打开或连接浏览器"
            
        self.browser.latest_tab.wait(seconds)
        return f"等待{seconds}秒成功"
    
    def get_current_tab(self):
        """获取当前标签页
        
        Returns:
            ChromiumTab: 当前标签页对象
        """
        if self.browser:
            self.current_tab = self.browser.latest_tab
        return self.current_tab
    
    def get_browser_info(self) -> Dict[str, Any]:
        """获取浏览器信息
        
        Returns:
            dict: 浏览器信息
        """
        if not self.browser or not self.current_tab:
            return {"error": "浏览器未连接"}
            
        return {
            "browser_connected": True,
            "current_tab_title": self.current_tab.title,
            "current_tab_url": self.current_tab.url,
            "current_tab_id": self.current_tab.tab_id
        }
    
    def close_browser(self) -> str:
        """关闭浏览器
        
        Returns:
            str: 关闭结果信息
        """
        if self.browser:
            self.browser.quit()
            self.browser = None
            self.current_tab = None
            return "浏览器已关闭"
        return "浏览器未连接"
    
    # 共享线程池
    _executor = None
    
    @classmethod
    def _get_executor(cls):
        """获取共享线程池"""
        if cls._executor is None:
            cls._executor = concurrent.futures.ThreadPoolExecutor(max_workers=2, thread_name_prefix="browser_")
        return cls._executor
    
    async def connect_with_timeout(self, config: Dict[str, Any] = None, 
                                   timeout: int = DEFAULT_CONNECT_TIMEOUT) -> Dict[str, Any]:
        """带超时控制的浏览器连接
        
        Args:
            config: 浏览器配置字典
            timeout: 超时时间（秒），默认30秒
            
        Returns:
            dict: 浏览器信息
            
        Raises:
            TimeoutError: 连接超时
            Exception: 其他连接错误
        """
        try:
            loop = asyncio.get_running_loop()
            future = loop.run_in_executor(
                self._get_executor(), 
                self.connect_or_open_browser, 
                config
            )
            result = await asyncio.wait_for(future, timeout=timeout)
            return result
        except asyncio.TimeoutError:
            self._cleanup_on_timeout()
            raise TimeoutError(f"浏览器连接超时（{timeout}秒），请检查浏览器是否正常运行")
        except Exception as e:
            self._cleanup_on_timeout()
            raise e
    
    def _cleanup_on_timeout(self):
        """超时时清理资源"""
        try:
            if self.browser:
                self.browser.quit()
        except:
            pass
        finally:
            self.browser = None
            self.current_tab = None