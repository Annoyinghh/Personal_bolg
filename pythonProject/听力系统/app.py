from flask import Flask, render_template, request, jsonify, send_file
import json
import os
import pyttsx3
import requests
import hashlib
import random
from translate import Translator
import sys

app = Flask(__name__)

# 百度翻译 API 配置
BAIDU_APP_ID = "20241107002196598"
BAIDU_SECRET_KEY = "6oq93jfapw5MgSICnJ0z"
BAIDU_TRANSLATE_URL = "https://fanyi-api.baidu.com/api/trans/vip/translate"

# 初始化语音引擎
engine = pyttsx3.init()
translator = Translator(to_lang="zh")

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS)
    return os.path.dirname(os.path.abspath(__file__))

def ensure_json_directory_exists():
    json_dir = os.path.join(get_base_path(), 'json')
    if not os.path.exists(json_dir):
        os.makedirs(json_dir)

def get_translation(text):
    if all('\u4e00' <= char <= '\u9fff' for char in text):
        return text

    salt = random.randint(32768, 65536)
    sign = BAIDU_APP_ID + text + str(salt) + BAIDU_SECRET_KEY
    sign = hashlib.md5(sign.encode('utf-8')).hexdigest()

    params = {
        "q": text,
        "from": "auto",
        "to": "zh",
        "appid": BAIDU_APP_ID,
        "salt": salt,
        "sign": sign
    }

    try:
        response = requests.get(BAIDU_TRANSLATE_URL, params=params)
        response_data = response.json()
        if "trans_result" in response_data:
            return response_data["trans_result"][0]["dst"]
        return text
    except Exception as e:
        print(f"Translation error: {e}")
        return text

def load_json_files():
    json_dir = os.path.join(get_base_path(), 'json')
    json_files = [f for f in os.listdir(json_dir) if f.endswith('.json')]
    return ["无"] + json_files

def read_json_file(filename):
    if filename == "无":
        return []
    
    try:
        json_path = os.path.join(get_base_path(), 'json', filename)
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading JSON file: {e}")
        return []

@app.route('/')
def index():
    json_files = load_json_files()
    return render_template('index.html', json_files=json_files)

@app.route('/get_translation', methods=['POST'])
def translate():
    text = request.json.get('text', '')
    translation = get_translation(text)
    return jsonify({'translation': translation})

@app.route('/save_words', methods=['POST'])
def save_words():
    data = request.json
    words = data.get('words', [])
    filename = data.get('filename', '')
    
    if not words:
        return jsonify({'success': False, 'message': '没有单词可保存'})
    
    if not filename.endswith('.json'):
        filename += '.json'
    
    ensure_json_directory_exists()
    filepath = os.path.join(get_base_path(), 'json', filename)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(words, f, ensure_ascii=False, indent=4)
        return jsonify({'success': True, 'message': '保存成功'})
    except Exception as e:
        print(f"Save error: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/get_words', methods=['GET'])
def get_words():
    filename = request.args.get('filename', '无')
    words = read_json_file(filename)
    return jsonify({'words': words})

@app.route('/delete_words', methods=['POST'])
def delete_words():
    filename = request.json.get('filename', '')
    if not filename or filename == "无":
        return jsonify({'success': False, 'message': '请选择要删除的文件'})
    
    if not filename.endswith('.json'):
        filename += '.json'
    
    try:
        filepath = os.path.join(get_base_path(), 'json', filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            return jsonify({'success': True, 'message': '删除成功'})
        else:
            return jsonify({'success': False, 'message': '文件不存在'})
    except Exception as e:
        print(f"Delete error: {e}")
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    ensure_json_directory_exists()
    app.run(debug=True) 