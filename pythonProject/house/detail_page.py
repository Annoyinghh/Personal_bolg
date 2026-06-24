from flask import Blueprint, render_template, jsonify, request
from models import House, User, Recommend
from sqlalchemy import func
from datetime import datetime, timedelta
from utils.regression_data import linear_model
from settings import db
from utils.pearson_recommend import recommend

# 创建蓝图，蓝图的名称为包的名称detail_page
detail_page = Blueprint('detail_page', __name__)


@detail_page.route('/house/<int:hid>')
def detail(hid):
    # 从数据库查询房源ID为hid的房源对象
    house = House.query.get(hid)
    # 获取房源对象的配套设施，比如床-宽带-洗衣机-空调-热水器-暖气
    facilities_str = house.facilities
    # 将分隔后的每个设施名称保存到列表中
    facilities_list = facilities_str.split('-')
    # return render_template('detail_page.html', house=house)
    # 判断用户是否处于登录状态下
    name = request.cookies.get('name')
    # 定义一个用于存放推荐房源的列表容器
    recommend_li = []
    if name:  # 在登录状态下
        user = User.query.filter(User.name == name).first()  # 获取用户对象
        # 获取用户对象的浏览记录，格式为'123，234，345'或者null
        seen_id_str = user.seen_id
        if seen_id_str:  # 存在浏览记录
            # 将浏览记录中保存的字符串转换成列表，比如'123，234，345'==>['123','234','345']
            seen_id_list = seen_id_str.split(',')
            set_id = set([int(i) for i in seen_id_list])  # 借助set()函数去重
            if hid not in set_id:  # 判断hid是否在浏览记录中
                new_seen_id_str = seen_id_str + ',' + str(hid)
                user.seen_id = new_seen_id_str
                db.session.commit()
        else:
            user.seen_id = str(hid)  # 直接将当前的hid插入到浏览记录中
            db.session.commit()

        # 查询house_recommend表中是否有当前用户对此房源的浏览记录
        info = Recommend.query.filter(Recommend.user_id == user.id, Recommend.house_id == house.id).first()
        # 第一种情况，该用户已经浏览过此房源，就对推荐表中score进行+1操作
        if info:
            new_score = info.score + 1
            info.score = new_score
            db.session.commit()
        # 第二种情况，该用户没有浏览过此房源，直接插入一条新的数据
        else:
            new_info = Recommend(user_id=user.id, house_id=house.id, title=house.title, address=house.address,
                                 block=house.block, score=1)
            db.session.add(new_info)
            db.session.commit()

        # 调用recommend()函数获取推荐结果
        result = recommend(user.id)
        # 推荐结果不为空，有推荐房源，此时返回推荐房源给用户
        if result:
            for recommend_hid, recommend_num in result:
                recommend_house = House.query.get(int(recommend_hid))
                recommend_li.append(recommend_house)
        # 推荐房源列表为空，此时需要给用户返回至多6条同小区的房源数据
        else:
            ordinary_recommend = House.query.filter(House.address == house.address).order_by(
                House.page_views.desc()).all()

            if len(ordinary_recommend) > 6:
                recommend_li = ordinary_recommend[:6]
            else:
                recommend_li = ordinary_recommend
    # 未登录状态下未返回同小区房源数据
    else:
        ordinary_recommend = House.query.filter(House.address == house.address).order_by(House.page_views.desc()).all()

        if len(ordinary_recommend) > 6:
            recommend_li = ordinary_recommend[:6]
        else:
            recommend_li = ordinary_recommend

    # return render_template('detail_page.html', house=house, facilities=facilities_list)
    return render_template('detail_page.html', house=house, facilities=facilities_list, recommend_li=recommend_li)

# 自定义过滤器，用于处理交通条件有无数据的情况

def deal_traffic_txt(word):
    if len(word) == 0 or word is None:
        return '暂无信息!'
    else:
        return word


# 添加过滤器
detail_page.add_app_template_filter(deal_traffic_txt, 'dealNone')


# 实现户型占比功能
@detail_page.route('/get/piedata/<block>')
def return_pie_data(block):
    # 过滤本地区的房源数据，按户型分类，对房源数量进行降序排序，获取符合要求的全部数据
    result = House.query.with_entities(House.rooms, func.count()).filter(House.block == block).group_by(
        House.rooms).order_by(func.count().desc()).all()
    data = []
    for one_house in result:
        data.append({'name': one_house[0], 'value': one_house[1]})
    return jsonify({'data': data})


# 实现本地区小区数量TOP20功能
@detail_page.route('/get/columndata/<block>')
def return_bar_data(block):
    # 过滤本地区的房源数据，按小区名称分类，对房源数量进行降序排序，获取符合要求的全部数据
    result = House.query.with_entities(House.address, func.count()).filter(House.block == block).group_by(
        House.address).order_by(func.count().desc()).all()
    name_list = []  # 存储本地区所有的小区名称
    num_list = []  # 存储小区的房源数量
    for addr, num in result:
        residence_name = addr.rsplit('-', 1)[1]  # rsplit()方法通过指定分隔符对字符串进行分割并返回一个列表，只不过是从字符串最后面开始分割。
        name_list.append(residence_name)
        num_list.append(num)
    if len(name_list) > 20:  # 判断小区数量是否大于20
        data = {'name_list_x': name_list[:20], 'num_list_y': num_list[:20]}  # 截断前20个元素
    else:
        data = {'name_list_x': name_list, 'num_list_y': num_list}
    return jsonify({'data': data})  # 转换为JSON格式返回
    """
      addr = 朝阳-朝阳公园-观湖国际
      rs = addr.rsplit('-', 1)    # 1代表分割次数，默认为分隔符在字符串中出现的总次数。
      输出结果rs是 ['朝阳-朝阳公园', '观湖国际']
    """

# 实现户型价格走势
@detail_page.route('/get/brokenlinedata/<block>')
def return_brokenline_data(block):
    # 时间序列
    time_stamp = House.query.with_entities(House.publish_time).filter(House.block == block).all()
    time_stamp.sort(reverse=True)  # 降序排列   最近时间的在前
    # print(time_stamp)
    # print(time_stamp[0][0])
    date_li = []
    for i in range(1, 14):  # 将time_stamp保存的秒数转换为"x月x日"格式的数据并添加到date_li列表中
        latest_release = datetime.fromtimestamp(int(time_stamp[0][0]))
        day = latest_release + timedelta(days=-i)
        date_li.append(day.strftime("%m-%d"))
    date_li.reverse()
    # 1室1厅的户型 统计房源近14天的平均价格
    result = House.query.with_entities(func.avg(House.price / House.area)).filter(House.block == block,
                                                                                  House.rooms == '1室1厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data = []
    for i in result[-14:]:
        data.append(round(i[0], 2))  # 四舍五入，保留2位小数
    # 2室1厅的户型
    result1 = House.query.with_entities(func.avg(House.price / House.area)).filter(House.block == block,
                                                                                   House.rooms == '2室1厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data1 = []
    for i in result1[-14:]:
        data1.append(round(i[0], 2))
    # 2室2厅的户型
    result2 = House.query.with_entities(func.avg(House.price / House.area)).filter(House.block == block,
                                                                                   House.rooms == '2室2厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data2 = []
    for i in result2[-14:]:
        data2.append(round(i[0], 2))
    # 3室2厅的户型
    result3 = House.query.with_entities(func.avg(House.price / House.area)).filter(House.block == block,
                                                                                   House.rooms == '3室2厅').group_by(
        House.publish_time).order_by(House.publish_time).all()
    data3 = []
    for i in result3[-14:]:
        data3.append(round(i[0], 2))
    # 转换为JSON格式返回
    return jsonify({'data': {'1室1厅': data, '2室1厅': data1, '2室2厅': data2, '3室2厅': data3, 'date_li': date_li}})

# 实现房价预测功能
@detail_page.route('/get/scatterdata/<block>')
def return_scatter_data(block):
    # 获取时间序列
    time_stamp = House.query.with_entities(House.publish_time).filter(House.block == block).all()
    time_stamp.sort(reverse=True)
    date_li = []
    for i in range(1, 30):  # 30天
        latest_release = datetime.fromtimestamp(int(time_stamp[0][0]))
        day = latest_release + timedelta(days=-i)
        date_li.append(day.strftime("%m-%d"))
    date_li.reverse()
    # 获取平均价格
    result = House.query.with_entities(func.avg(House.price / House.area)).filter(House.block == block).group_by(
        House.publish_time).order_by(House.publish_time).all()
    data = []
    x = []
    y = []
    for index, i in enumerate(result):
        x.append([index])  # 二维数组
        y.append(round(i[0], 2))
        data.append([index, round(i[0], 2)])
    # 对未来一天的价格进行预测
    predict_value = len(data)
    predict_outcome = linear_model(x, y, predict_value)
    p_outcome = round(predict_outcome[0], 2)
    # 将预测的数据添加入data中
    data.append([predict_value, p_outcome])
    return jsonify({'data': {'data-predict': data, 'date_li': date_li}})
