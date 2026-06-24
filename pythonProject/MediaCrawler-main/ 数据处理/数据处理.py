import pandas as pd
import jieba
import matplotlib.pyplot as plt
import matplotlib
from wordcloud import WordCloud
from collections import Counter
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation
import pyLDAvis
import pyLDAvis.sklearn
from snownlp import SnowNLP


# 设置支持中文的字体
matplotlib.rcParams['font.family'] = 'SimHei'  # 使用黑体字体
matplotlib.rcParams['axes.unicode_minus'] = False  # 显示负号


# 加载停用词列表
def load_stopwords(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        stopwords = set(file.read().splitlines())  # 停用词列表
    return stopwords


# 加载中文停用词文件
stopwords = load_stopwords('stopwords.txt')  # 假设停用词文件命名为stopwords.txt


# 导入情感词典
def load_emotion_lexicon(pos_file, neg_file):
    with open(pos_file, 'r') as f:
        positive_words = set(f.read().splitlines())
    with open(neg_file, 'r') as f:
        negative_words = set(f.read().splitlines())
    return positive_words, negative_words


positive_words, negative_words = load_emotion_lexicon("正面情感词语（中文）.txt", "负面情感词语（中文）.txt")

# 读取 CSV 文件
notes_df1 = pd.read_csv("../1_search_contents_2025-03-28.csv")  # 第一组文章数据
notes_df2 = pd.read_csv("../2_search_contents_2025-03-28.csv")  # 第二组文章数据
notes_df3 = pd.read_csv("../3_search_contents_2025-03-28.csv")  # 第三组文章数据

comments_df1 = pd.read_csv("../1_search_comments_2025-03-28.csv")  # 第一组评论数据
comments_df2 = pd.read_csv("../2_search_comments_2025-03-28.csv")  # 第二组评论数据
comments_df3 = pd.read_csv("../3_search_comments_2025-03-28.csv")  # 第三组评论数据

# 合并所有 CSV 数据
notes_df = pd.concat([notes_df1, notes_df2, notes_df3], ignore_index=True)
comments_df = pd.concat([comments_df1, comments_df2, comments_df3], ignore_index=True)

# 关联评论和文章
merged_df = comments_df.merge(notes_df, on="note_id", how="left")

# 关键词分类规则
category_keywords = {
    "非遗体验": ["非遗", "传统", "手工艺", "匠人", "作品","技艺"],
    "服务评价": ["服务", "体验", "态度", "环境", "消费"],
    "文化认知": ["文化", "历史", "风俗", "习俗", "民族"]
}


# 文章分类函数
def classify_article(row):
    text = str(row["tag_list"]) + " " + str(row["desc"])  # 合并标签和描述
    for category, keywords in category_keywords.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "其他"


# 文章分类
merged_df["category"] = merged_df.apply(classify_article, axis=1)


# 分词处理函数（包括去除停用词）
def generate_wordcloud(text_list, category):
    text = " ".join(text_list)  # 连接所有文本
    words = jieba.lcut(text)  # 分词
    words = [word for word in words if len(word) > 1 and word not in stopwords]  # 过滤单字词和停用词
    word_counts = Counter(words)  # 统计词频

    # 生成词云
    wordcloud = WordCloud(font_path="msyh.ttc", width=800, height=400,
                          background_color="white").generate_from_frequencies(word_counts)

    # 显示词云
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation="bilinear")
    plt.axis("off")
    plt.title(f"{category} 词云")
    plt.show()


# 生成各类别的词云
for category in category_keywords.keys():
    category_comments = merged_df[merged_df["category"] == category]["content"].dropna().tolist()
    generate_wordcloud(category_comments, category)


# (四) 基于情感词典的情感倾向分析

# 处理多重否定函数（改进版：返回否定因子）
def get_negation_factor(text):
    negation_words = {"不", "没", "未", "无"}  # 常见的中文否定词，可扩展
    words = jieba.lcut(text)
    neg_count = sum(1 for word in words if word in negation_words)
    # 如果否定词数量为奇数，则返回 -1，否则返回 1
    return -1 if neg_count % 2 == 1 else 1


# 计算情感得分
def sentiment_analysis_with_lexicon(text):
    if not isinstance(text, str) or not text.strip():  # 处理空文本
        return 0.5  # 设为中性

    words = jieba.lcut(text)  # 分词
    sentiment_score = SnowNLP(text).sentiments  # 使用 SnowNLP 获取基础情感分数

    # 词典匹配情感词
    positive_count = sum(1 for word in words if word in positive_words)
    negative_count = sum(1 for word in words if word in negative_words)

    # 计算得分
    score = sentiment_score  # 以 SnowNLP 结果为基础
    if positive_count > negative_count:
        score += 0.1  # 偏正面
    elif negative_count > positive_count:
        score -= 0.1  # 偏负面

    # 确保得分在 0~1 之间
    score = max(0, min(1, score))
    return score


# 计算每条评论的情感得分
merged_df['sentiment'] = merged_df['content'].fillna("").apply(sentiment_analysis_with_lexicon)

# 设置情感标签
def sentiment_label(score):
    if score > 0.6:
        return '正面'
    elif score < 0.4:
        return '负面'
    else:
        return '中性'

merged_df['sentiment_label'] = merged_df['sentiment'].apply(sentiment_label)

# 统计结果
sentiment_distribution = merged_df.groupby(['category', 'sentiment_label']).size().unstack(fill_value=0)
print(sentiment_distribution)

# 可视化
sentiment_distribution.plot(kind='bar', stacked=True, figsize=(10, 6))
plt.title("情感倾向分析")
plt.ylabel("评论数")
plt.show()

# 提取评论文本
comments = merged_df['content'].dropna().tolist()

# 分词和去除停用词
def preprocess_text(text):
    words = jieba.lcut(text)
    return ' '.join([word for word in words if word not in stopwords and len(word) > 1])

processed_comments = [preprocess_text(comment) for comment in comments]

# 构建词频矩阵
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(processed_comments)

# 训练 LDA 模型，设定 5 个主题
lda = LatentDirichletAllocation(n_components=5, random_state=42)
lda.fit(X)

# 打印每个主题的前 10 个关键词
def print_topics(model, feature_names, n_top_words):
    for topic_idx, topic in enumerate(model.components_):
        print(f"主题 {topic_idx + 1}:")
        print(" ".join([feature_names[i] for i in topic.argsort()[:-n_top_words - 1:-1]]))
        print("\n")

# 修改如下：用 get_feature_names_out()
print("LDA 主题分析结果:")
print_topics(lda, vectorizer.get_feature_names_out(), 10)


panel = pyLDAvis.sklearn.prepare(lda, X, vectorizer)
pyLDAvis.show(panel)  # 展示 LDA 主题的可视化

