from flask import Flask, render_template, request, jsonify, send_file, url_for
import os
import shutil
import subprocess
from werkzeug.utils import secure_filename
import sys
import torch
import urllib.request
import time

app = Flask(__name__)

# 获取当前文件所在目录的绝对路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 配置上传文件存储路径
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 限制上传文件大小为16MB

# 固定模型路径（使用绝对路径）
MODEL_PATH = os.path.join(BASE_DIR, 'runs', 'train', 'exp24', 'weights', 'best.pt')

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(image_path):
    try:
        # 清空并创建检测结果文件夹
        result_dir = os.path.join(BASE_DIR, "runs", "detect", "exp")
        if os.path.exists(result_dir):
            shutil.rmtree(result_dir)
        os.makedirs(result_dir)
        
        # 切换到YOLOv7目录
        original_dir = os.getcwd()
        os.chdir(BASE_DIR)
        
        try:
            # 构建命令
            command = [
                sys.executable,
                os.path.join(BASE_DIR, "detect.py"),
                "--weights", MODEL_PATH,
                "--img", "640",
                "--conf", "0.25",
                "--source", image_path,
                "--project", os.path.join(BASE_DIR, "runs", "detect"),
                "--name", "exp",
                "--exist-ok",
                "--device", "cpu"  # 强制使用CPU
            ]
            
            # 设置环境变量
            env = os.environ.copy()
            env["PYTHONPATH"] = BASE_DIR
            
            # 运行命令
            result = subprocess.run(
                command,
                check=True,
                env=env,
                capture_output=True,
                text=True,
                cwd=BASE_DIR
            )
            
            # 检查结果图片是否存在
            result_img_path = os.path.join(result_dir, "output.jpg")
            if os.path.exists(result_img_path):
                return True, result_img_path
            else:
                return False, "检测结果未生成"
                
        except subprocess.CalledProcessError as e:
            error_msg = f'检测过程出错: {str(e)}\n'
            if e.stdout:
                error_msg += f'输出: {e.stdout}\n'
            if e.stderr:
                error_msg += f'错误: {e.stderr}'
            return False, error_msg
            
        finally:
            # 恢复原始工作目录
            os.chdir(original_dir)
            
    except Exception as e:
        return False, f'发生未知错误: {str(e)}'

@app.route('/')
def index():
    image_url = request.args.get('image')
    if image_url:
        try:
            # 生成唯一的文件名
            filename = f"{int(time.time())}_{secure_filename(image_url)}"
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            # 下载图片
            urllib.request.urlretrieve(image_url, image_path)
            
            # 处理图片
            success, result = process_image(image_path)
            
            if success:
                return render_template('index.html', result_image='/result')
            else:
                return render_template('index.html', error=result)
                
        except Exception as e:
            return render_template('index.html', error=f'处理图片时出错: {str(e)}')
    
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'image' not in request.files:
        return jsonify({'error': '请上传图片文件'}), 400
    
    image_file = request.files['image']
    
    if image_file.filename == '':
        return jsonify({'error': '未选择文件'}), 400
    
    if not allowed_file(image_file.filename):
        return jsonify({'error': '不支持的文件类型'}), 400
    
    try:
        # 保存上传的图片
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(image_file.filename))
        image_file.save(image_path)
        
        # 处理图片
        success, result = process_image(image_path)
        
        if success:
            return jsonify({
                'success': True,
                'message': '检测完成',
                'result_path': '/result'
            })
        else:
            return jsonify({'error': result}), 500
            
    except Exception as e:
        return jsonify({'error': f'发生未知错误: {str(e)}'}), 500

@app.route('/result')
def get_result():
    result_path = os.path.join(BASE_DIR, "runs", "detect", "exp", "output.jpg")
    if os.path.exists(result_path):
        return send_file(result_path, mimetype='image/jpeg')
    return jsonify({'error': '结果图片不存在'}), 404

if __name__ == '__main__':
    # 确保在正确的目录中运行
    os.chdir(BASE_DIR)
    # 设置允许的主机
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True) 