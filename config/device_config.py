# config/device_config.py
"""设备配置管理"""


class DeviceConfig:
    """设备配置类"""

    # 设备信息
    DEVICE_NAME = "8KE0219604011442"
    PLATFORM_VERSION = "10"
    PLATFORM_NAME = "Android"

    # Appium服务地址
    APPIUM_HOST = "127.0.0.1"
    APPIUM_PORT = 4723
    APPIUM_URL = f"http://{APPIUM_HOST}:{APPIUM_PORT}"

    # 超时设置
    IMPLICIT_WAIT = 10
    EXPLICIT_WAIT = 20
    PAGE_LOAD_TIMEOUT = 30

    # Appium系统端口
    SYSTEM_PORT = 8201

    # 测试应用信息
    DEFAULT_APP_PACKAGE = "com.android.settings"
    DEFAULT_APP_ACTIVITY = ".Settings"

    # ===== 蓝牙配置 =====
    BT_SETTINGS_PACKAGE = "com.android.settings"
    BT_SETTINGS_ACTIVITY = ".Settings"

    # 目标蓝牙设备（你的设备）
    TARGET_BT_DEVICE = "COBALT12"  # ← 更新为你的蓝牙设备名

    # 备用设备列表
    TARGET_BT_DEVICES = [
        "COBALT12",  # 你的设备
        "M2 PLUS",  # 备用设备1
    ]

    # 蓝牙PIN码
    BT_DEFAULT_PIN = "0000"


class TestData:
    """测试数据配置"""

    # 搜索关键词
    SEARCH_KEYWORDS = ["WLAN", "蓝牙", "显示", "声音"]

    # 蓝牙相关
    BT_TEST_DEVICE = "COBALT12"  # ← 更新为你的蓝牙设备名