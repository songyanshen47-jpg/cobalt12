# tests/test_settings.py
"""设置模块测试用例"""

import pytest
from utils.logger import log


class TestSettings:
    """设置页面测试类"""

    def test_search_function(self, settings_page):
        """测试搜索功能"""
        log.info("测试场景：验证搜索功能")

        # 点击搜索按钮
        settings_page.click_search()

        # 输入搜索关键词
        settings_page.search("WLAN")

        # 验证搜索结果（这里需要根据实际情况添加断言）
        # assert settings_page.is_element_present(settings_page.WIFI_OPTION)

        log.info("搜索功能测试通过")

    def test_click_wifi(self, settings_page):
        """测试点击WLAN"""
        log.info("测试场景：点击WLAN选项")

        # 点击WLAN选项
        wifi_page = settings_page.click_wifi()

        # 验证进入WLAN页面
        assert wifi_page.is_wifi_page_displayed(), "未进入WLAN页面"

        log.info("WLAN选项点击测试通过")

    @pytest.mark.parametrize("keyword", ["WLAN", "蓝牙", "显示"])
    def test_multiple_search(self, settings_page, keyword):
        """参数化测试：多个搜索关键词"""
        log.info(f"测试场景：搜索关键词 '{keyword}'")

        settings_page.click_search()
        settings_page.search(keyword)

        # 验证搜索结果...
        log.info(f"搜索 '{keyword}' 测试完成")