import matplotlib
import pandas as pd
import jieba
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.decomposition import LatentDirichletAllocation
import pyLDAvis
import pyLDAvis.sklearn
import sklearn

print(sklearn.__version__)

# 设置支持中文的字体
matplotlib.rcParams['font.family'] = 'SimHei'
matplotlib.rcParams['axes.unicode_minus'] = False

# 读取数据
merged_df = pd.read_csv("sentiment_results.csv")

# 加载停用词
def load_stopwords(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return set(file.read().splitlines())

stopwords = load_stopwords('stopwords.txt')

# 预处理评论文本
def preprocess_text(text):
    words = jieba.lcut(text)
    return ' '.join([word for word in words if word not in stopwords and len(word) > 1])

comments = merged_df['content'].dropna().tolist()
processed_comments = [preprocess_text(comment) for comment in comments]

# 词频矩阵
vectorizer = CountVectorizer()
X = vectorizer.fit_transform(processed_comments)

# 训练 LDA 模型，调整主题数为 3
lda = LatentDirichletAllocation(n_components=3, random_state=42)
lda.fit(X)

# 主题匹配
topic_names = ["非遗体验", "服务评价", "文化认知"]

def print_named_topics(model, feature_names, n_top_words, topic_names):
    for topic_idx, topic in enumerate(model.components_):
        print(f"主题 {topic_idx + 1}（{topic_names[topic_idx]}）:")
        print(" ".join([feature_names[i] for i in topic.argsort()[:-n_top_words - 1:-1]]))
        print("\n")

print("LDA 主题分析结果:")
print_named_topics(lda, vectorizer.get_feature_names_out(), 10, topic_names)

# 可视化
panel = pyLDAvis.sklearn.prepare(lda, X, vectorizer)
pyLDAvis.show(panel, open_browser=False, local=False)


