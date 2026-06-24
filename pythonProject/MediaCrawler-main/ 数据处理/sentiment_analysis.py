from collections import Counter
import matplotlib
import pandas as pd
import jieba
from snownlp import SnowNLP
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from PIL import Image
import numpy as np
import re

# 设置支持中文的字体
matplotlib.rcParams['font.family'] = 'SimHei'  # 使用黑体字体
matplotlib.rcParams['axes.unicode_minus'] = False  # 显示负号

# 读取预处理数据
merged_df = pd.read_csv("processed_data.csv")

# 加载情感词典
def load_emotion_lexicon(pos_file, neg_file):
    with open(pos_file, 'r') as f:
        positive_words = set(f.read().splitlines())
    with open(neg_file, 'r') as f:
        negative_words = set(f.read().splitlines())
    return positive_words, negative_words

positive_words, negative_words = load_emotion_lexicon("正面情感词语（中文）.txt", "负面情感词语（中文）.txt")

# 计算情感得分
def sentiment_analysis(text):
    if not isinstance(text, str) or not text.strip():
        return 0.5

    words = jieba.lcut(text)
    score = SnowNLP(text).sentiments
    positive_count = sum(1 for word in words if word in positive_words)
    negative_count = sum(1 for word in words if word in negative_words)

    if positive_count > negative_count:
        score += 0.1
    elif negative_count > positive_count:
        score -= 0.1

    return max(0, min(1, score))

merged_df['content'] = merged_df[['content_x', 'content_y']].bfill(axis=1).iloc[:, 0]
merged_df['sentiment'] = merged_df['content'].fillna("").apply(sentiment_analysis)

# 设置情感标签
def sentiment_label(score):
    if score > 0.6:
        return '正面'
    elif score < 0.4:
        return '负面'
    return '中性'

# 过滤掉 category 为 "其他" 的评论
merged_df = merged_df[merged_df['category'] != '其他']
merged_df['sentiment_label'] = merged_df['sentiment'].apply(sentiment_label)

# 统计并可视化
sentiment_distribution = merged_df.groupby(['category', 'sentiment_label']).size().unstack(fill_value=0)
sentiment_distribution.plot(kind='bar', stacked=True, figsize=(10, 6))
plt.title("情感倾向分析")
plt.ylabel("评论数")
plt.show()

# 保存结果
merged_df.to_csv("sentiment_results.csv", index=False)

# 读取停用词
def load_stopwords(stopwords_file):
    with open(stopwords_file, 'r', encoding='utf-8') as f:
        stopwords = set(f.read().splitlines())
    return stopwords

stopwords = load_stopwords("stopwords.txt")  # 读取停用词

# 预处理文本：分词，去除特殊字符、停用词和重复词
def preprocess_text(text):
    words = jieba.lcut(text)  # 使用 jieba 分词
    words = [word for word in words if word not in stopwords and len(word) > 1 and re.match(r'^[\u4e00-\u9fa5a-zA-Z0-9]+$', word)]  # 过滤停用词和无效字符
    return ' '.join(words)

# 生成词云
def generate_wordcloud(text, background_image_path, category_name):
    # 读取背景图片
    background_image = np.array(Image.open(background_image_path))

    # 创建词云对象
    wordcloud = WordCloud(
        background_color="white",
        mask=background_image,
        contour_width=1,
        contour_color="black",
        font_path="C:/Windows/Fonts/simhei.ttf",  # 中文字体路径
        max_words=200,
        width=800,
        height=600
    ).generate(text)

    # 显示词云
    plt.figure(figsize=(10, 6))
    plt.imshow(wordcloud, interpolation="bilinear")
    plt.axis("off")

    # 获取图片中心坐标
    center_x, center_y = wordcloud.width // 2, wordcloud.height // 2

    # 在正中心显示类别名称
    plt.text(
        center_x, center_y, category_name, fontsize=40, color='black',
        ha='center', va='center', bbox=dict(facecolor='white', alpha=0.6, edgecolor='black', boxstyle='round,pad=0.5')
    )

    plt.show()

# 为每个类别生成词云
categories = ["非遗体验", "服务评价", "文化认知"]  # 只选取这三类

for category in categories:
    category_comments = merged_df[merged_df['category'] == category]['content']
    text = ' '.join(category_comments.dropna().astype(str))  # 合并所有评论文本
    processed_text = preprocess_text(text)  # 预处理文本
    background_image_path = "background_image.jpg"  # 修改为实际的背景图片路径
    generate_wordcloud(processed_text, background_image_path, category)



# 计算词频
def get_top_words(text, top_n=20):
    words = text.split()
    word_counts = Counter(words).most_common(top_n)
    return pd.DataFrame(word_counts, columns=["词语", "频次"])


# 绘制词频柱状图
def plot_top_words(top_words_df, category_name):
    plt.figure(figsize=(10, 6))
    plt.barh(top_words_df["词语"], top_words_df["频次"], color="skyblue")
    plt.xlabel("频次")
    plt.ylabel("词语")
    plt.title(f"{category_name} - 词频 Top 20")
    plt.gca().invert_yaxis()  # 让最高频的词在顶部
    plt.show()


# 生成词云+词频可视化
for category in categories:
    category_comments = merged_df[merged_df['category'] == category]['content'].dropna().astype(str)
    if category_comments.empty:
        print(f"跳过 {category}，无有效文本")
        continue

    text = ' '.join(category_comments)
    processed_text = preprocess_text(text)

    # 计算词频
    top_words_df = get_top_words(processed_text, top_n=20)

    # 显示表格
    print(f"\n【{category} 类别 - 词频 Top 20】")
    print(top_words_df.to_string(index=False))

    # 绘制词频柱状图
    plot_top_words(top_words_df, category)

    # 生成词云
    generate_wordcloud(processed_text, background_image_path, category)

