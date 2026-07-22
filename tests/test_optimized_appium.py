# tests/test_optimized_appium.py（华为手机适配版）
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pytest
import time


class TestHuaweiSettings:
    """华为手机设置测试"""

    @pytest.fixture
    def driver(self):
        options = UiAutomator2Options()
        options.platform_name = "Android"
        options.device_name = "Android"
        options.automation_name = "UiAutomator2"
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        yield driver
        driver.quit()

    def test_open_settings_and_search(self, driver):
        """测试打开设置并搜索"""
        # 打开设置
        driver.activate_app("com.android.settings")
        wait = WebDriverWait(driver, 15)
        time.sleep(2)

        print("✅ 已打开设置")

        # 尝试多种方式查找搜索按钮（华为手机特定）
        search_methods = [
            # 华为手机常见的搜索按钮定位
            (AppiumBy.ID, "com.android.settings:id/search"),
            (AppiumBy.ID, "com.android.settings:id/search_icon"),
            (AppiumBy.XPATH, "//*[@text='搜索']"),
            (AppiumBy.XPATH, "//*[@content-desc='搜索']"),
            (AppiumBy.XPATH, "//*[contains(@resource-id, 'search')]"),
            (AppiumBy.XPATH, "//android.widget.ImageView[contains(@content-desc, '搜索')]"),
        ]

        search_btn = None
        for by, value in search_methods:
            try:
                search_btn = wait.until(
                    EC.element_to_be_clickable((by, value))
                )
                print(f"✅ 找到搜索按钮: {by}={value}")
                break
            except:
                continue

        if search_btn is None:
            pytest.fail("未找到搜索按钮")

        search_btn.click()
        print("✅ 已点击搜索")

        # 等待输入框
        time.sleep(1)

        # 查找输入框
        input_methods = [
            (AppiumBy.ID, "android:id/search_src_text"),
            (AppiumBy.XPATH, "//android.widget.EditText"),
            (AppiumBy.CLASS_NAME, "android.widget.EditText"),
        ]

        search_input = None
        for by, value in input_methods:
            try:
                search_input = wait.until(
                    EC.presence_of_element_located((by, value))
                )
                print(f"✅ 找到输入框: {by}={value}")
                break
            except:
                continue

        if search_input is None:
            pytest.fail("未找到搜索输入框")

        search_input.send_keys("WLAN")
        print("✅ 已输入 WLAN")

        time.sleep(2)

        # 验证搜索结果
        assert "WLAN" in driver.page_source or "wlan" in driver.page_source.lower()
        print("✅ 测试通过")