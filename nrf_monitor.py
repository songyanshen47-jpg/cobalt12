# tests/nrf_monitor.py
"""
极速优化的 Appium 监听脚本
策略：
1. 禁用一切 Appium 隐式等待和动画超时。
2. 缓存底层的 WebElement 对象，直接轮询控件的内存属性，跳过繁重的 DOM 树查找过程。
3. 发生 StaleReference（界面刷新导致对象失效）时，使用原生 Resource ID 极速重连。
"""

import sys
import os
import time
import subprocess
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

def get_device_id():
    """获取当前连接的设备"""
    result = subprocess.run("adb devices", shell=True, capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')[1:]
    for line in lines:
        if line.strip() and 'device' in line and 'offline' not in line:
            return line.split('\t')[0].strip()
    return None

def monitor_nrf_extreme():
    device_id = get_device_id()
    if not device_id:
        print("❌ 未找到连接的手机设备")
        return

    print(f"📱 使用设备: {device_id}")
    print("🚀 正在连接 Appium (请确保 nRF Connect 已经连接设备并开启了通知)...")

    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = device_id
    options.udid = device_id
    options.automation_name = "UiAutomator2"
    options.no_reset = True
    options.app_package = "no.nordicsemi.android.mcp"
    options.app_activity = "no.nordicsemi.android.mcp.MainActivity"
    
    # 极速参数配置
    options.set_capability("appium:disableWindowAnimation", True)
    options.set_capability("appium:skipServerInstallation", True)
    options.set_capability("appium:ignoreUnimportantViews", True) # 忽略不可见的背景元素，极大加快检索速度

    try:
        driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
    except Exception as e:
        print(f"❌ Appium 连接失败: {e}")
        return

    # 禁用底层 UIAutomator 的等待闲置机制，让它不要等动画结束直接返回
    try:
        driver.update_settings({
            "waitForIdleTimeout": 0,
            "waitForSelectorTimeout": 0,
            "actionAcknowledgmentTimeout": 0
        })
    except:
        pass

    print("🔍 正在定位数据流控件 (首次寻址可能需要 1-2 秒)...")
    
    # 默认猜测的 ID
    resource_id = "no.nordicsemi.android.mcp:id/value" 
    
    try:
        # 首次用 XPath 精准找到元素，以提取它真正的 resource-id
        el = driver.find_element(by=AppiumBy.XPATH, value='//*[contains(@text, "Value: (0x)")]')
        actual_id = el.get_attribute("resourceId")
        if actual_id:
            resource_id = actual_id
    except:
        pass
        
    print(f"✅ 定位完成，使用极速 ID 轮询机制: {resource_id}")
    print("-" * 60)
    print("📡 正在监听数据 (尽全力捕获所有数据帧)... 按 Ctrl+C 退出")
    print("-" * 60)
    
    last_val = None
    count = 0
    cached_element = None
    
    try:
        while True:
            try:
                # 如果缓存的元素对象丢失了，重新通过极速 ID 查找
                if cached_element is None:
                    elements = driver.find_elements(by=AppiumBy.ID, value=resource_id)
                    # 倒序遍历（因为 Notify 通常在比较靠下的特征值中）
                    for e in reversed(elements):
                        t = e.text
                        if t and "Value: (0x) 44" in t:
                            cached_element = e
                            break

                # 直接访问缓存对象的 text 属性（仅产生一次轻量级 HTTP 请求，耗时 10~20ms）
                if cached_element is not None:
                    text = cached_element.text
                    if text != last_val and "Value: (0x) 44" in text:
                        last_val = text
                        count += 1
                        
                        # 毫秒级时间戳
                        ms_time = time.strftime('%H:%M:%S.') + f"{int(time.time() * 1000) % 1000:03d}"
                        hex_str = text.replace("Value: (0x)", "").replace("-", "").strip()
                        
                        print(f"[{ms_time}] 📥 [包 #{count}] 极速捕获: {hex_str}")
            except Exception as e:
                # 触发了 StaleElementReferenceException 或其他异常（通常是因为 UI 发生严重重排或刷新）
                # 丢弃缓存对象，下个循环重新寻找
                cached_element = None
                
            # 休眠 30 毫秒（逼近物理屏幕的刷新极限）
            time.sleep(0.03)

    except KeyboardInterrupt:
        print("\n⏹️ 停止监听")
    finally:
        driver.quit()

if __name__ == "__main__":
    monitor_nrf_extreme()
