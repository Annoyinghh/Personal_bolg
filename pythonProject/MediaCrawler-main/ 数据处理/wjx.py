import requests
from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import random
import time

from webdriver_manager.chrome import ChromeDriverManager


# 处理题目的函数
def process_questions(driver):
    question_info = []
    num = 1  # 从 1 开始查找

    while True:
        try:
            # 查找题目容器
            question_container = driver.find_element(By.ID, f'div{num}')

            # 判断题目类型（不再判断是矩阵还是其他类型，直接处理 6-16）
            if num >= 6 and num <= 16:
                question_type = 'matrix'  # 直接当作矩阵题处理
                question_info.append({'num': num, 'type': question_type})

                # 处理矩阵题
                jvzheng(driver, num)

            elif question_container.find_elements(By.CSS_SELECTOR, '.ui-radio'):
                question_type = 'single'
                question_info.append({'num': num, 'type': question_type})

            elif question_container.find_elements(By.CSS_SELECTOR, '.ui-checkbox'):
                question_type = 'multiple'
                question_info.append({'num': num, 'type': question_type})

            else:
                print(f"题目 {num} 不是单选、多选或矩阵题，跳过。")
                num += 1
                continue

            num += 1  # 继续查找下一个题目

        except NoSuchElementException:
            print("所有题目已遍历完毕。")
            break

    print(f"所有题目类型: {question_info}")
    return question_info

# 处理矩阵题目
def jvzheng(driver, num):
    # 确保 num 是可迭代的
    if isinstance(num, int):
        num = [num]  # 如果是单个整数，就转换成列表
    elif not isinstance(num, (list, range)):
        print(f"⚠️ 参数 `num` 不是整数或列表，跳过执行。")
        return

    # 预定义权重
    w = [
        [0.09, 0.18, 0.73],
        [0.015, 0.096, 0.889],
        [0.096, 0.09, 0.814],
    ]

    for index, n_um in enumerate(num):
        try:
            # 定位矩阵题目
            jvs = driver.find_element(By.ID, f'div{n_um}')
            jv = jvs.find_elements(By.CSS_SELECTOR, 'a')

            if not jv:
                print(f"⚠️ 题目 {n_um} 没有选项，跳过。")
                continue

            # 确保索引不会超出 w 长度
            weight_index = index % len(w)
            selected_option = random.choices(jv, weights=w[weight_index], k=1)[0]

            # 点击选项
            selected_option.click()
            print(f"✅ 题目 {n_um} 选择了 `{selected_option.get_attribute('dval')}`")

            # 模拟用户点击间隔
            time.sleep(random.uniform(0.5, 2.0))

        except NoSuchElementException:
            print(f"⚠️ 题目 {n_um} 不存在，跳过。")
        except Exception as e:
            print(f"❌ 处理题目 {n_um} 时出错: {e}")

    # 等待一段时间，模拟用户操作
    time.sleep(random.uniform(1, 3))


# 滚动页面的函数
def gundong(driver, distance):
    js = f"var q=document.documentElement.scrollTop={distance}"
    driver.execute_script(js)
    time.sleep(0.5)


# 单选题处理函数
# 处理单选题（适配 column1 和 column2 two_column）
def danxuan(driver, nums):
    for num in nums:  # 遍历所有题目的 num
        try:
            # 查找可能包含单选题的容器，兼容 column1 和 column2 two_column
            question_containers = driver.find_elements(By.CSS_SELECTOR, f"#div{num} > div.ui-controlgroup")

            for container in question_containers:
                # 获取单选项
                ans = container.find_elements(By.CSS_SELECTOR, '.ui-radio')
                if ans:  # 确保有单选项
                    random.choice(ans).click()  # 随机选择一个选项并点击
                    time.sleep(random.uniform(0.5, 1.5))  # 随机延时，模拟真人操作
        except Exception as e:
            print(f"错误: {e}，跳过题目 {num}")


# 多选题处理函数
def duoxuan(driver, nums):
    for num in nums:  # 遍历所有题目的 num
        try:
            duo = driver.find_elements(By.CSS_SELECTOR, f"#div{num} > div.ui-controlgroup.column1")
            for answer in duo:
                # 获取多选项
                ans = answer.find_elements(By.CSS_SELECTOR, '.ui-checkbox')
                if ans:  # 确保有多选项
                    # 随机选择 1 到 3 个选项
                    for _ in range(random.randint(2, 6)):
                        random.choice(ans).click()  # 随机选择一个选项并点击
                time.sleep(random.randint(0, 1))  # 随机延时
        except Exception as e:
            print(f"错误: {e}，跳过题目 {num}")


def tiankong(driver, num, ai_answer=None):
    # 确保只使用AI模型生成的答案
    if ai_answer:
        answer = ai_answer  # 使用AI模型生成的答案
    else:
        raise ValueError("AI answer is required, no fallback options allowed.")  # 如果没有AI答案，抛出异常


def renzheng(driver):
    bth = driver.find_element_by_css_selector(
        '#layui-layer1 > div.layui-layer-btn.layui-layer-btn- > a.layui-layer-btn0')
    bth.click()
    time.sleep(1)
    rectBottom = driver.find_element_by_css_selector('#rectBottom')
    rectBottom.click()
    time.sleep(5)


def ai_get_answer(prompt):
    api_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer YOUR_API_KEY"  # 替换为你的API密钥
    }
    data = {
        "model": "glm-4-air",  # 使用GLM-4系列中的适合模型
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    }
    response = requests.post(api_url, json=data, headers=headers)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        print(f"Error: {response.status_code}")
        return None


def huakuai():
    # 省略滑块模拟部分代码
    pass


def zonghe(times):
    for i in range(0, times):
        # 配置启动浏览器
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")  # 最大化窗口

        # 使用 ChromeDriverManager 自动安装并配置 chromedriver
        service = Service(ChromeDriverManager().install())

        # 启动浏览器并访问网页
        driver = webdriver.Chrome(service=service, options=options)

        # 其他操作...
        driver.get('https://www.wjx.cn/vm/t2FKKqk.aspx')

        # 执行问卷填写任务
        # 获取所有题目信息
        question_info = process_questions(driver)

        # 分离单选题和多选题
        single_choice_nums = [q['num'] for q in question_info if q['type'] == 'single']
        multiple_choice_nums = [q['num'] for q in question_info if q['type'] == 'multiple']
        matrix_table_nums = [q['num'] for q in question_info if q['type'] == 'matrix']
        # 处理单选题
        danxuan(driver, single_choice_nums)

        # 处理多选题
        duoxuan(driver, multiple_choice_nums)

        # 处理矩阵题
        jvzheng(driver, matrix_table_nums)

        gundong(driver, 600)  # 滚动屏幕

        tiankong(driver, 3, ai_answer="AI生成的答案")  # 填空题

        # 提交表单
        time.sleep(random.randint(0, 1))
        driver.find_element(by=By.CSS_SELECTOR, value='#ctlNext').click()
        time.sleep(4)

        renzheng(driver)  # 智能验证
        huakuai()  # 滑块验证
        print(f'已经提交了{i + 1}次问卷')

        time.sleep(4)
        driver.quit()  # 退出浏览器


if __name__ == "__main__":
    zonghe(2)
