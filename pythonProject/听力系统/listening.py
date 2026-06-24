import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog
import requests
import hashlib
import random
import json
import pyttsx3
import time
import os
import sys
import threading
from translate import Translator
from tkinter import simpledialog

json_words = []
engine = pyttsx3.init()
translator = Translator(to_lang="zh")
running = False
stop_requested = False  # 用于控制停止标志

BAIDU_APP_ID = "20241107002196598"
BAIDU_SECRET_KEY = "6oq93jfapw5MgSICnJ0z"

# 百度翻译 API 请求地址
BAIDU_TRANSLATE_URL = "https://fanyi-api.baidu.com/api/trans/vip/translate"


# 检查并创建 JSON 文件夹
def ensure_json_directory_exists():
    if not os.path.exists('json'):
        os.makedirs('json')


def play_audio(text):
    engine.say(text)
    engine.runAndWait()


def get_translation(text):
    # 判断是否为中文字符，如果是则不进行翻译，直接返回原文
    if all('\u4e00' <= char <= '\u9fff' for char in text):  # 判断是否为中文
        return text

    salt = random.randint(32768, 65536)  # 随机生成一个 salt 值
    sign = BAIDU_APP_ID + text + str(salt) + BAIDU_SECRET_KEY  # 计算 sign 值
    sign = hashlib.md5(sign.encode('utf-8')).hexdigest()  # 进行 md5 哈希处理

    # 请求参数
    params = {
        "q": text,
        "from": "auto",  # 自动检测源语言
        "to": "zh",  # 目标语言为中文
        "appid": BAIDU_APP_ID,
        "salt": salt,
        "sign": sign
    }

    try:
        # 发送请求
        response = requests.get(BAIDU_TRANSLATE_URL, params=params)
        response_data = response.json()

        # 返回翻译结果
        if "trans_result" in response_data:
            return response_data["trans_result"][0]["dst"]
        else:
            # 如果翻译失败，返回原文
            return text
    except Exception as e:
        # 如果请求出错，返回原文
        return text


def load_json_files():
    # 获取 JSON 目录的路径
    if getattr(sys, 'frozen', False):
        base_path = os.path.join(sys._MEIPASS, 'json')
    else:
        base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'json')

    json_files = [f for f in os.listdir(base_path) if f.endswith('.json')]
    return json_files


def load_json_files():
    # 获取 JSON 目录的路径
    if getattr(sys, 'frozen', False):
        base_path = os.path.join(sys._MEIPASS, 'json')
    else:
        base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'json')

    json_files = [f for f in os.listdir(base_path) if f.endswith('.json')]
    return ["无"] + json_files  # 在文件列表前加上“无”选项


def read_json_file(filename):
    if filename == "无":  # 如果没有选择 JSON 文件，返回空列表
        return []  # 返回空列表，表示没有 JSON 文件，允许继续练习

    if getattr(sys, 'frozen', False):
        base_path = os.path.join(sys._MEIPASS, 'json')
    else:
        base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'json')

    json_path = os.path.join(base_path, filename)

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        # 如果文件找不到，直接返回空列表
        return []  # 返回空列表，不再弹出错误消息
    except json.JSONDecodeError:
        messagebox.showerror("文件错误", f"文件格式不正确: {filename}")
        return []  # 返回空列表，表示该文件有问题


def save_as_json():
    word_list = text_entry.get("1.0", "end-1c").strip().split('\n')
    if not word_list:
        messagebox.showerror("错误", "请先输入一些单词")
        return

    filename = simpledialog.askstring("保存为", "请输入文件名（不包含扩展名）:")
    if filename:
        filename += ".json"
        # 确保 json 目录存在
        base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'json')
        os.makedirs(base_path, exist_ok=True)  # 创建目录

        # 构建完整的文件路径
        json_file_path = os.path.join(base_path, filename)

        # 保存为 JSON 文件
        with open(json_file_path, 'w', encoding='utf-8') as f:
            json.dump(word_list, f, ensure_ascii=False)

        messagebox.showinfo("保存成功", f"文件已保存为 {json_file_path}")
        update_json_file_menu()  # 更新下拉菜单


def update_json_file_menu():
    json_files = load_json_files()
    json_file_menu['menu'].delete(0, 'end')
    for file in json_files:
        json_file_menu['menu'].add_command(label=file, command=tk._setit(json_file_var, file))
    json_file_var.set(json_files[0] if json_files else "无")  # 设置默认值


def stop_practice():
    global stop_requested
    stop_requested = True  # 设置停止标志


def start_practice_thread():
    global running, stop_requested
    running = True
    stop_requested = False

    words = text_entry.get("1.0", "end-1c").split('\n')
    try:
        num_repeats = int(repeats_var.get())
    except ValueError:
        messagebox.showerror("输入错误", "请选择有效的重复次数")
        return

    merge_with_json = merge_var.get() == 1
    word_list = [word.strip() for word in words if word.strip()]

    # 读取 JSON 文件的内容，如果没有选择 JSON 文件就返回空列表
    selected_json_file = json_file_var.get()
    json_words = read_json_file(selected_json_file)  # 直接读取文件

    # 如果合并，使用合并的单词列表，否则只用输入的单词或 JSON 中的单词
    if merge_with_json:
        combined_word_list = word_list + json_words
    else:
        combined_word_list = word_list if word_list else json_words

    if not combined_word_list:
        messagebox.showerror("错误", "没有单词可以播放")
        return

    audio_files = [(word, num_repeats) for word in combined_word_list]
    random.shuffle(audio_files)

    for word, _ in audio_files:
        if stop_requested:
            break  # 如果停止标志为 True，跳出循环

        for i in range(_):
            if stop_requested:
                break  # 如果停止标志为 True，跳出循环

            print(f"正在播放单词：{word}")
            play_audio(word)
            time.sleep(1.5)
            translation = get_translation(word)
            print(f"正在播放翻译：{translation}")
            play_audio(translation)
            time.sleep(1.5)

    if not stop_requested:
        messagebox.showinfo("完成", "听力练习结束！")
    else:
        messagebox.showinfo("停止", "听力练习已终止！")


def start_practice():
    # 使用线程启动练习
    practice_thread = threading.Thread(target=start_practice_thread)
    practice_thread.daemon = True  # 使线程在主程序退出时自动结束
    practice_thread.start()


# 创建主窗口之前确保 JSON 目录存在
ensure_json_directory_exists()

# 创建主窗口
app = tk.Tk()
app.title("听力练习程序")

# 单词输入框
tk.Label(app, text="请输入要练习的单词（每行一个单词）：").pack()
text_entry = tk.Text(app, height=10, width=30)
text_entry.pack()

# 播放次数下拉菜单
tk.Label(app, text="每个单词播放的次数：").pack()
repeats_var = tk.StringVar(app)
repeats_menu = tk.OptionMenu(app, repeats_var, *range(1, 6))
repeats_var.set('')
repeats_menu.pack()

# JSON 文件选择下拉菜单
tk.Label(app, text="选择听力文件：").pack()
json_file_var = tk.StringVar(app)
json_files = load_json_files()
json_file_menu = tk.OptionMenu(app, json_file_var, *(json_files if json_files else ["无"]))
json_file_menu.pack()

# 合并 JSON 和输入单词的选择框
merge_var = tk.IntVar()
merge_check = tk.Checkbutton(app, text="合并词库和输入单词播放", variable=merge_var)
merge_check.pack()

# 保存按钮
tk.Button(app, text="保存为 JSON", command=save_as_json).pack()
# 开始和终止按钮
tk.Button(app, text="开始练习", command=start_practice).pack()
tk.Button(app, text="终止练习", command=stop_practice).pack()

app.mainloop()
