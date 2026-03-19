import sys
import numpy as np
import base64
import json
import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime
import logging
import traceback
import cv2
import dlib
from sklearn.decomposition import PCA

# 配置日志
import io
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('face_recognition_script.log', encoding='utf-8'),
        logging.StreamHandler(io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace'))
    ]
)
logger = logging.getLogger(__name__)

# 获取当前文件所在目录的绝对路径
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据库配置
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'database': 'blog_db',
    'raise_on_warnings': True
}

# 初始化人脸检测器和特征提取器
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(os.path.join(CURRENT_DIR, 'shape_predictor_68_face_landmarks.dat'))
face_recognition_model = dlib.face_recognition_model_v1(os.path.join(CURRENT_DIR, 'dlib_face_recognition_resnet_model_v1.dat'))

def get_db_connection():
    """获取数据库连接"""
    try:
        logger.debug("尝试连接数据库...")
        connection = mysql.connector.connect(**DB_CONFIG)
        logger.debug("数据库连接成功")
        return connection
    except Error as e:
        logger.error(f"数据库连接错误: {str(e)}")
        logger.error(traceback.format_exc())
        print(json.dumps({
            "success": False,
            "message": f"数据库连接错误: {str(e)}"
        }), file=sys.stderr)
        sys.exit(1)

def extract_features(image_path):
    """从图片中提取人脸特征"""
    try:
        logger.debug(f"开始从图片 {image_path} 提取人脸特征")
        # 读取图片
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        # 转换为RGB格式
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # 检测人脸
        faces = detector(rgb_image)
        if not faces:
            raise ValueError("未检测到人脸")
        
        # 获取第一个人脸的特征点
        face = faces[0]
        shape = predictor(rgb_image, face)
        
        # 提取人脸特征
        face_encoding = np.array(face_recognition_model.compute_face_descriptor(rgb_image, shape))
        
        # 将特征数据转换为float16类型以减小数据大小
        face_encoding = face_encoding.astype(np.float16)
        
        logger.debug("人脸特征提取成功")
        return face_encoding
    except Exception as e:
        logger.error(f"提取人脸特征失败: {str(e)}")
        logger.error(traceback.format_exc())
        raise

def save_face_features(user_id, image_path):
    """保存人脸特征到数据库"""
    connection = None
    try:
        # 提取人脸特征
        face_encoding = extract_features(image_path)
        
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # 将二进制数据转换为base64编码
        face_data = base64.b64encode(face_encoding.tobytes()).decode('utf-8')
        
        # 保存人脸图片
        image_dir = "face_images"
        if not os.path.exists(image_dir):
            os.makedirs(image_dir)
            
        image_filename = f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
        target_image_path = os.path.join(image_dir, image_filename)
        
        # 复制图片到目标目录
        cv2.imwrite(target_image_path, cv2.imread(image_path))
        
        # 插入或更新人脸特征
        sql = """
        INSERT INTO face_info (user_id, face_data, face_image) 
        VALUES (%s, %s, %s) 
        ON DUPLICATE KEY UPDATE 
            face_data = %s,
            face_image = %s,
            updated_at = CURRENT_TIMESTAMP(6)
        """
        cursor.execute(sql, (
            user_id, 
            face_data, 
            target_image_path,
            face_data,
            target_image_path
        ))
        connection.commit()
        
        print(json.dumps({
            "success": True,
            "message": "人脸特征保存成功"
        }))
    except Exception as e:
        print(json.dumps({
            "success": False,
            "message": f"保存人脸特征失败: {str(e)}"
        }))
        sys.exit(1)
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

def match_face(face_encoding):
    """匹配人脸特征"""
    connection = None
    try:
        # 将输入的人脸特征转换为float16类型
        face_encoding = face_encoding.astype(np.float16)
        
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # 获取所有用户的人脸特征
        logger.debug("开始查询数据库中的所有人脸特征")
        cursor.execute("SELECT user_id, face_data FROM face_info")
        results = cursor.fetchall()
        logger.debug(f"查询到 {len(results)} 条人脸特征记录")
        
        if not results:
            logger.warning("数据库中没有存储的人脸特征")
            print(json.dumps({
                "success": False,
                "code": "FACE_NOT_REGISTERED",
                "message": "未注册人脸，请先注册人脸信息"
            }))
            return
        
        # 将当前人脸特征与数据库中的特征进行比对
        for user_id, stored_data in results:
            try:
                # 将存储的base64编码数据解码为二进制，然后转换为numpy数组
                stored_encoding = np.frombuffer(base64.b64decode(stored_data), dtype=np.float16)
                
                # 计算距离
                distance = np.linalg.norm(face_encoding - stored_encoding)
                logger.debug(f"用户 {user_id} 的人脸距离: {distance}")
                
                # 如果距离小于阈值，认为是同一个人
                if distance < 0.6:
                    username = get_username_by_id(user_id)
                    logger.info(f"找到匹配的用户: {username} (ID: {user_id})")
                    print(json.dumps({
                        "success": True,
                        "code": "FACE_MATCHED",
                        "user_id": user_id,
                        "username": username
                    }))
                    return
            except Exception as e:
                logger.error(f"处理用户 {user_id} 的人脸特征时出错: {str(e)}")
                continue
        
        logger.warning("未找到匹配的人脸")
        print(json.dumps({
            "success": False,
            "code": "FACE_NOT_MATCHED",
            "message": "未找到匹配的人脸，请确保已注册人脸信息"
        }))
    except Error as e:
        logger.error(f"人脸匹配失败: {str(e)}")
        logger.error(traceback.format_exc())
        print(json.dumps({
            "success": False,
            "code": "FACE_MATCH_ERROR",
            "message": f"人脸匹配失败: {str(e)}"
        }), file=sys.stderr)
        sys.exit(1)
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()
            logger.debug("数据库连接已关闭")

def get_username_by_id(user_id):
    """根据用户ID获取用户名"""
    connection = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        logger.debug(f"查询用户ID {user_id} 的用户名")
        cursor.execute("SELECT username FROM users WHERE id = %s", (user_id,))
        result = cursor.fetchone()
        
        if result:
            logger.debug(f"找到用户名: {result[0]}")
            return result[0]
        logger.warning(f"未找到用户ID {user_id} 的用户名")
        return None
    except Error as e:
        logger.error(f"获取用户名失败: {str(e)}")
        logger.error(traceback.format_exc())
        return None
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()
            logger.debug("数据库连接已关闭")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({
            "success": False,
            "message": "参数不足"
        }), file=sys.stderr)
        sys.exit(1)
        
    command = sys.argv[1]
    
    if command == 'save':
        if len(sys.argv) != 4:
            print(json.dumps({
                "success": False,
                "message": "保存人脸特征需要提供用户ID和图片路径"
            }), file=sys.stderr)
            sys.exit(1)
            
        user_id = sys.argv[2]
        image_path = sys.argv[3]
        save_face_features(user_id, image_path)
        
    elif command == 'match':
        if len(sys.argv) != 3:
            print(json.dumps({
                "success": False,
                "message": "匹配人脸需要提供图片路径"
            }), file=sys.stderr)
            sys.exit(1)
            
        image_path = sys.argv[2]
        face_encoding = extract_features(image_path)
        match_face(face_encoding)
        
    else:
        print(json.dumps({
            "success": False,
            "message": f"未知命令: {command}"
        }), file=sys.stderr)
        sys.exit(1) 