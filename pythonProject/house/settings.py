from flask_sqlalchemy import SQLAlchemy
# 导入PyMySQL库，调用方法将PyMySQL库当作MySQLdb库使用
# import pymysql
# pymysql.install_as_MySQLdb()

# 创建flask-sqlalchemy的实例对象
db = SQLAlchemy()


class Config:
    # 设置调试模式默认值
    DEBUG = False
    # 指定数据库的链接地址
    # SQLALCHEMY_DATABASE_URI = 'mysql://root:123456@localhost/house'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost/sys'
