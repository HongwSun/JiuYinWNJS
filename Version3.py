# _*_coding : utf-8 _*_
# @Time : 2025/7/110:34
# @Author : Gushen

import requests
import time
import json
import random
from playwright.sync_api import sync_playwright
import configparser

def load_config():
    config = configparser.ConfigParser()
    config.read('config.ini')
    return {
        'item_id': config.getint('settings', 'item_id'),
        'answer': config.get('settings', 'answer'),
        'reset_password': config.get('settings', 'reset_password')
    }

# 获取订单号
def get_order_id(item_id,cookie_header):
    timestamp = int(time.time() * 1000)
    url = f"http://jishi.woniu.com/jiuyin/saveTradeOrder.do?itemId={item_id}&rename=false&_={timestamp}"
    headers = {
    "GET": "/jiuyin/findNoticeGoods.do?pageIndex=1&_=1750769972738 HTTP/1.1",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Encoding": "gzip, deflate",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Connection": "keep-alive",
    "Cookie": cookie_header,
    "Host": "jishi.woniu.com",
    "Referer": "http://jishi.woniu.com/resources/9yin/goodsPage.html",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest"
}
    # 使用session保持会话
    session = requests.Session()
    try:
        # 发送请求
        response = session.get(url, headers=headers, allow_redirects=False)

        # UTF-8解码
        response.encoding = 'utf-8'

        # 解析JSON
        data = json.loads(response.text)
        order_id = data[0]['orderId']

        # 生成支付URL界面
        payment_url = f"http://jishi.woniu.com/resources/9yin/orderConfirmPage.html?orderId={order_id}"
        return {
            'order_id': order_id,
            'payment_url': payment_url,
            'session': session,
        }

    except Exception as e:
        print(f"发生错误: {str(e)}")
        return None

# 支付
def pay_money(answer,resetPassowrd,result,page):
    page.goto(result['payment_url'])

    page.click("//a[@class='yeBtn red_btn' and contains(text(),'余额付款')]", timeout=5000)

    delay = random.uniform(0, 1)
    time.sleep(delay)

    page.click("//a[@class='submit_btn red_btn' and contains(text(),'确定')]", timeout=5000)
    page.fill("input[name='answer']", answer)
    page.fill("input[name='resetPassowrd']", resetPassowrd)
    page.click("//a[@class='red_btn submit_btn' and contains(text(),'确定')]", timeout=5000)

# 执行
if __name__ == "__main__":
    # 需要的操作：
    # 1、命令行启动 chrome.exe --remote-debugging-port=12345 --start-maximized --user-data-dir="E:\playwright_chrome"
    # 2、进入集市，登录。http://jishi.woniu.com/resources/9yin/goodsPage.html#selling
    # 3、修改配置文件（config.ini）：集市角色的编号item_id、密保问题answer、支付密码reset_password

    cfg = load_config()
    item_id = cfg['item_id']
    answer = cfg['answer']
    resetPassowrd = cfg['reset_password']

    #1. 创建 Playwright 实例
    p = sync_playwright().start()
    # 2. 通过 CDP 连接已存在的浏览器实例
    browser = p.chromium.connect_over_cdp('http://localhost:12345/')
    # 3. 获取浏览器中的所有上下文（通常至少有一个）
    contexts = browser.contexts
    # 4. 获取第一个浏览器上下文
    first_context = contexts[0]
    # 5. 获取该上下文中的所有页面
    pages = first_context.pages
    # 6. 获取第一个页面对象
    page = pages[0]

    cookies = first_context.cookies()
    # 转换为请求头格式
    cookie_header = "; ".join([f"{c['name']}={c['value']}" for c in cookies])

    # 获取支付页面
    count = 1
    result = None
    print("开始获取支付url")
    while(result == None):
        result = get_order_id(item_id,cookie_header)

    if result:
        print(f"支付URL: {result['payment_url']}")
    else:
        print("\n=== 获取失败 ===")

    # 支付
    pay_money(answer,resetPassowrd,result,page)













