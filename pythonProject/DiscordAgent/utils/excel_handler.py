import pandas as pd
from utils.logger_handler import logger
import os

def read_discord_excel(file_path: str):
    """
    读取 Discord 导出的 Excel 文件
    期望列名: author_name, created_at, content
    """
    if not os.path.exists(file_path):
        logger.error(f"Excel文件不存在: {file_path}")
        return None
    
    try:
        df = pd.read_excel(file_path)
        # 确保时间列是 datetime 类型
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at'])
        return df
    except Exception as e:
        logger.error(f"读取Excel出错: {str(e)}")
        return None

def save_analysis_excel(df, output_path: str):
    """
    保存分析后的 Excel 文件
    """
    try:
        df.to_excel(output_path, index=False)
        logger.info(f"分析结果已保存至: {output_path}")
        return True
    except Exception as e:
        logger.error(f"保存Excel出错: {str(e)}")
        return False
