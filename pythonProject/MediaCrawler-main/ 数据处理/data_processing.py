import pandas as pd
import jieba

# 加载停用词列表
def load_stopwords(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return set(file.read().splitlines())

stopwords = load_stopwords('stopwords.txt')

# 读取 CSV 文件
notes_df1 = pd.read_csv("../data/xhs/1_search_comments_2025-03-28.csv")
notes_df2 = pd.read_csv("../data/xhs/2_search_contents_2025-03-28.csv")
notes_df3 = pd.read_csv("../data/xhs/3_search_contents_2025-03-28.csv")

comments_df1 = pd.read_csv("../data/xhs/1_search_comments_2025-03-28.csv")
comments_df2 = pd.read_csv("../data/xhs/2_search_comments_2025-03-28.csv")
comments_df3 = pd.read_csv("../data/xhs/3_search_comments_2025-03-28.csv")

# 合并数据
notes_df = pd.concat([notes_df1, notes_df2, notes_df3], ignore_index=True)
comments_df = pd.concat([comments_df1, comments_df2, comments_df3], ignore_index=True)

# 关联评论和文章
merged_df = comments_df.merge(notes_df, on="note_id", how="left")

# 关键词分类
category_keywords = {
    "非遗体验": ["非遗", "传统", "手工艺", "匠人", "作品", "技艺"],
    "服务评价": ["服务", "体验", "态度", "环境", "消费"],
    "文化认知": ["文化", "历史", "风俗", "习俗", "民族"]
}

def classify_article(row):
    text = str(row["tag_list"]) + " " + str(row["desc"])
    for category, keywords in category_keywords.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "其他"

merged_df["category"] = merged_df.apply(classify_article, axis=1)

# 保存处理后的数据
merged_df.to_csv("processed_data.csv", index=False)
