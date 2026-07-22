# config/capabilities.py
"""Appium启动参数配置"""

from appium.options.android import UiAutomator2Options
from config.device_config import DeviceConfig


class CapabilityBuilder:
    """启动参数构建器"""

    @staticmethod
    def get_default_options():
        """获取默认配置"""
        options = UiAutomator2Options()

        # 基础配置
        options.platform_name = DeviceConfig.PLATFORM_NAME
        options.device_name = DeviceConfig.DEVICE_NAME
        options.udid = DeviceConfig.DEVICE_NAME
        options.platform_version = DeviceConfig.PLATFORM_VERSION
        options.automation_name = "UiAutomator2"

        # 应用配置
        options.app_package = DeviceConfig.DEFAULT_APP_PACKAGE
        options.app_activity = DeviceConfig.DEFAULT_APP_ACTIVITY

        # 关键：跳过所有初始化，避免之前的错误
        options.skip_unlock = True
        options.skip_device_initialization = True
        options.ignore_hidden_api_policy_error = True

        # 端口配置 - 避免冲突
        if hasattr(DeviceConfig, 'SYSTEM_PORT'):
            options.system_port = DeviceConfig.SYSTEM_PORT

        # 其他设置
        options.no_reset = True
        options.auto_grant_permissions = True
        options.new_command_timeout = 180

        return options

    @staticmethod
    def get_custom_options(app_package=None, app_activity=None, **kwargs):
        """获取自定义配置"""
        options = CapabilityBuilder.get_default_options()

        if app_package:
            options.app_package = app_package
        if app_activity:
            options.app_activity = app_activity

        for key, value in kwargs.items():
            options.set_capability(key, value)

        return options