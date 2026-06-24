from flask import Flask, Response, jsonify, request
from flask_cors import CORS
import cv2
import numpy as np
import base64
import face_recognition
import os
import subprocess
import json
from datetime import datetime
import traceback
import logging
import tempfile
import sys
import uuid

# 配置日志
import io
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')),
        logging.FileHandler('face_recognition.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# 添加一个测试日志
logger.debug("Python服务启动，日志系统初始化完成")

app = Flask(__name__)
CORS(app)

# 获取当前文件所在目录的绝对路径
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_RECOGNITION_SCRIPT = os.path.join(CURRENT_DIR, 'face_recognition.py')

# 全局变量存储摄像头对象
camera = None

def get_camera():
    global camera
    if camera is None:
        # 尝试不同的摄像头索引
        for i in range(2):  # 尝试前两个摄像头索引
            try:
                temp_camera = cv2.VideoCapture(i)
                if temp_camera.isOpened():
                    ret, frame = temp_camera.read()
                    if ret:
                        logger.info(f"成功打开摄像头 {i}")
                        camera = temp_camera
                        return camera
                    temp_camera.release()
            except Exception as e:
                logger.error(f"尝试打开摄像头 {i} 失败: {str(e)}")
                continue
        
        # 如果所有尝试都失败，抛出异常
        raise Exception("无法打开任何摄像头")
    return camera

@app.route('/api/face/capture')
def capture():
    try:
        cap = get_camera()
        ret, frame = cap.read()
        if not ret:
            logger.error("无法读取摄像头画面")
            return jsonify({'error': '无法读取摄像头画面'}), 500
        
        # 将图像编码为JPEG格式
        _, buffer = cv2.imencode('.jpg', frame)
        # 转换为base64
        jpg_as_text = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({'image': jpg_as_text})
    except Exception as e:
        logger.error(f"捕获摄像头画面失败: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/api/face/recognize', methods=['POST'])
def recognize():
    try:
        # 获取上传的图片数据
        image_data = request.json.get('image')
        if not image_data:
            logger.error("未提供图片数据")
            return jsonify({'error': '未提供图片数据'}), 400
        
        # 创建临时文件保存图片数据
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
            # 解码base64图片数据
            image_bytes = base64.b64decode(image_data.split(',')[1])
            temp_file.write(image_bytes)
            temp_file_path = temp_file.name
        
        try:
            logger.debug("开始调用人脸识别脚本")
            logger.debug(f"脚本路径: {FACE_RECOGNITION_SCRIPT}")
            # 调用Python脚本进行人脸匹配
            result = subprocess.run(
                ['python', FACE_RECOGNITION_SCRIPT, 'match', temp_file_path],
                capture_output=True,
                text=True,
                cwd=CURRENT_DIR  # 设置工作目录
            )
            
            logger.debug(f"人脸识别脚本返回码: {result.returncode}")
            logger.debug(f"人脸识别脚本输出: {result.stdout}")
            if result.stderr:
                logger.error(f"人脸识别脚本错误: {result.stderr}")
            
            # 解析结果
            if result.returncode == 0:
                try:
                    response = json.loads(result.stdout)
                    if response.get('success'):
                        return jsonify({
                            'success': True,
                            'user_id': response.get('user_id'),
                            'username': response.get('username')
                        })
                    else:
                        return jsonify({
                            'success': False,
                            'error': response.get('message', '人脸识别失败')
                        }), 400
                except json.JSONDecodeError as e:
                    logger.error(f"解析人脸识别结果失败: {str(e)}")
                    logger.error(f"原始输出: {result.stdout}")
                    return jsonify({
                        'success': False,
                        'error': '解析人脸识别结果失败'
                    }), 500
            else:
                try:
                    error = json.loads(result.stderr)
                    return jsonify({
                        'success': False,
                        'error': error.get('message', '人脸识别失败')
                    }), 500
                except json.JSONDecodeError as e:
                    logger.error(f"解析错误信息失败: {str(e)}")
                    logger.error(f"原始错误: {result.stderr}")
                    return jsonify({
                        'success': False,
                        'error': '人脸识别失败'
                    }), 500
        finally:
            # 删除临时文件
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.error(f"删除临时文件失败: {str(e)}")
            
    except Exception as e:
        logger.error(f"人脸识别请求处理失败: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/face/register', methods=['POST'])
def register():
    try:
        logger.debug("收到人脸注册请求")
        logger.debug(f"请求头: {dict(request.headers)}")
        logger.debug(f"表单数据: {request.form}")
        logger.debug(f"文件数据: {request.files}")
        
        # 获取用户ID和图片数据
        user_id = request.form.get('userId')
        image_data = request.files.get('image')
        
        logger.debug(f"用户ID: {user_id}")
        logger.debug(f"是否收到图片: {image_data is not None}")
        
        if not user_id:
            logger.error("缺少用户ID")
            return jsonify({
                'success': False,
                'error': '缺少用户ID'
            }), 400
            
        if not image_data:
            logger.error("缺少图片数据")
            return jsonify({
                'success': False,
                'error': '缺少图片数据'
            }), 400
            
        # 保存图片到临时文件
        temp_image_path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}.jpg")
        logger.debug(f"保存临时图片到: {temp_image_path}")
        image_data.save(temp_image_path)
        
        # 调用人脸注册脚本
        logger.debug("开始调用人脸注册脚本")
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face_recognition.py')
        logger.debug(f"脚本路径: {script_path}")
        
        result = subprocess.run(
            [sys.executable, script_path, 'save', user_id, temp_image_path],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace'
        )
        
        logger.debug(f"人脸注册脚本返回码: {result.returncode}")
        logger.debug(f"人脸注册脚本输出: {result.stdout}")
        
        if result.stderr:
            logger.error(f"人脸注册脚本错误: {result.stderr}")
            
        # 从输出中提取 JSON 数据（同时检查 stdout 和 stderr）
        json_data = None
        for line in (result.stdout + '\n' + result.stderr).splitlines():
            try:
                stripped = line.strip()
                if stripped.startswith('{'):
                    json_data = json.loads(stripped)
                    break
            except json.JSONDecodeError:
                continue
                
        if not json_data:
            logger.error("无法解析脚本输出")
            raise Exception('无法解析脚本输出')
            
        if not json_data.get('success'):
            logger.error(f"人脸注册失败: {json_data.get('message')}")
            raise Exception(json_data.get('message', '人脸注册失败'))
            
        logger.info("人脸注册成功")
        return jsonify({
            'success': True,
            'message': '人脸注册成功'
        })
        
    except Exception as e:
        logger.error(f"人脸注册请求处理失败: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': str(e),
            'error': str(e)
        }), 500
    finally:
        # 清理临时文件
        if 'temp_image_path' in locals() and os.path.exists(temp_image_path):
            logger.debug(f"清理临时文件: {temp_image_path}")
            os.remove(temp_image_path)

if __name__ == '__main__':
    # 确保face_images目录存在
    if not os.path.exists('face_images'):
        os.makedirs('face_images')
    # 修改 host 为 0.0.0.0 使其在局域网中可访问
    app.run(host='0.0.0.0', port=5000, debug=True) 