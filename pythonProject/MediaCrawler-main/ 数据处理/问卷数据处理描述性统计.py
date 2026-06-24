import pandas as pd
import numpy as np
import re
from scipy.stats import skew, kurtosis

# 读取 Excel 数据
data = pd.read_excel('问卷.xlsx', engine='openpyxl')

# **去掉表头的编号和特殊字符，移除“您的”部分**
new_columns = {col: re.sub(r'^\d+\.', '', col).split('【')[0].strip().replace('您的', '') for col in data.columns}
data.rename(columns=new_columns, inplace=True)

# **打印清理后的列名**
print("清理后的列名：", data.columns)

# 替换性别列中的数值为实际性别标签
data['性别'] = data['性别:'].map({1: '男', 2: '女'})
data['年龄'] = data['年龄:'].map({
    1: '18岁以下', 2: '18-25岁', 3: '26-35岁', 4: '36-45岁', 5: '56岁以上'
})
data['职业'] = data['职业:'].map({
    1: '学生', 2: '自由职业', 3: '企业员工', 4: '公务员/事业单位', 5: '退休人员', 6: '其他'
})
data['教育程度'] = data['教育程度:'].map({
    1: '初中及以下', 2: '高中/中专', 3: '本科/大专', 4: '硕士及以上'
})
data['月均收入'] = data['月均收入（及可支配的金额）:'].map({
    1: '3000元以下', 2: '3000-5000元', 3: '5001-8000元', 4: '8000元以上'
})

# **1. 频率分析（性别、年龄、职业、月收入）**
columns_to_analyze = ['性别', '年龄', '职业', '教育程度', '月均收入']

for col in columns_to_analyze:
    freq = data[col].value_counts(normalize=True).mul(100).round(2)
    result = " | ".join([f"{value}: {percentage}%" for value, percentage in freq.items()])
    print(f"{col} 频率分析: {result}")

# **2. 描述性统计（数值型变量）**
numeric_columns = ['年龄:', '职业:', '性别:', '月均收入（及可支配的金额）:']

stats_data = {
    "N": [],
    "最小值": [],
    "最大值": [],
    "均值": [],
    "标准偏差": [],
    "偏度": [],
    "偏度标准误": [],
    "峰度": [],
    "峰度标准误": []
}

for col in numeric_columns:
    stats_data["N"].append(data[col].count())
    stats_data["最小值"].append(data[col].min())
    stats_data["最大值"].append(data[col].max())
    stats_data["均值"].append(round(data[col].mean(), 2))
    stats_data["标准偏差"].append(round(data[col].std(), 3))
    stats_data["偏度"].append(round(skew(data[col], nan_policy='omit'), 3))
    stats_data["偏度标准误"].append(round(1.0 / np.sqrt(data[col].count()), 3))
    stats_data["峰度"].append(round(kurtosis(data[col], nan_policy='omit'), 3))
    stats_data["峰度标准误"].append(round(2.0 / np.sqrt(data[col].count()), 3))

# **转换为 DataFrame 并输出**
stats_df = pd.DataFrame(stats_data, index=["年龄", "职业", "性别", "月均收入"])
print("\n描述性统计结果：\n", stats_df)
