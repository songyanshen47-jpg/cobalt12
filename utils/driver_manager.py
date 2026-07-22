# utils/driver_manager.py
"""驱动管理工具"""

from appium import webdriver
from config.capabilities import CapabilityBuilder
from config.device_config import DeviceConfig
from utils.logger import log
import subprocess
import time


class DriverManager:
    """驱动管理器（单例模式）"""

    _instance = None
    _driver = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _kill_port(self, port):
        """杀掉占用指定端口的进程"""
        if not port:
            return
        try:
            result = subprocess.run(
                f'netstat -ano | findstr :{port}',
                capture_output=True, text=True, shell=True
            )
            for line in result.stdout.split('\n'):
                if 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        pid = parts[-1]
                        subprocess.run(f'taskkill /F /PID {pid}',
                                       capture_output=True, shell=True)
                        log.info(f"已杀掉占用端口 {port} 的进程 PID: {pid}")
        except Exception as e:
            log.warning(f"清理端口失败: {e}")

    def get_driver(self):
        """获取驱动实例"""
        if self._driver is None:
            self._create_driver()
        return self._driver

    def _create_driver(self):
        """创建驱动"""
        # 清理端口（如果有配置）
        if hasattr(DeviceConfig, 'SYSTEM_PORT'):
            self._kill_port(DeviceConfig.SYSTEM_PORT)

        log.info(f"正在连接Appium服务: {DeviceConfig.APPIUM_URL}")
        log.info(f"使用设备: {DeviceConfig.DEVICE_NAME}")

        options = CapabilityBuilder.get_default_options()

        try:
            self._driver = webdriver.Remote(DeviceConfig.APPIUM_URL, options=options)
            # 设置隐式等待
            self._driver.implicitly_wait(DeviceConfig.IMPLICIT_WAIT)
            log.info("驱动创建成功")
        except Exception as e:
            log.error(f"驱动创建失败: {e}")
            raise

    def quit_driver(self):
        """退出驱动"""
        if self._driver:
            log.info("正在关闭驱动...")
            try:
                self._driver.quit()
            except Exception as e:
                log.warning(f"关闭驱动时出错: {e}")
            finally:
                self._driver = None
                log.info("驱动已关闭")