import pandas as pd
import re

# 读取 Excel 数据
data = pd.read_excel('问卷.xlsx', engine='openpyxl')

# **清理表头**
new_columns = {col: re.sub(r'\d+\.', '', col).split('【')[0].strip().replace('您的', '') for col in data.columns}
data.rename(columns=new_columns, inplace=True)

# **定义“近五年到非遗地游览次数”列名**
heritage_column = '近五年您到具有非遗属性的目的地游览的次数（具有浓厚传统文化氛围或记忆的地点或场所。）：'  # 请根据实际 Excel 表头修改

# **检查列是否存在**
if heritage_column in data.columns:
    # 映射 1-5 为具体文本
    mapping = {1: '1次', 2: '2~3次', 3: '4~5次', 4: '5次以上', 5: '没有'}
    data[heritage_column] = data[heritage_column].map(mapping)

    # 计算频数（包括缺失值统计）
    freq_table = data[heritage_column].value_counts(dropna=False).reindex(mapping.values(), fill_value=0)

    # 计算百分比
    total_count = len(data)
    valid_count = freq_table.sum()  # 有效总数（不包含 NaN）
    percent = (freq_table / total_count * 100).round(2)  # 总样本占比
    valid_percent = (freq_table / valid_count * 100).round(2)  # 有效样本占比
    cumulative_percent = valid_percent.cumsum()  # 累积百分比

    # 汇总表格
    result_df = pd.DataFrame({
        '频率': freq_table,
        '百分比': percent,
        '有效百分比': valid_percent,
        '累积百分比': cumulative_percent
    })

    # 打印表格
    print(result_df)
else:
    print(f"\n警告：找不到列 {heritage_column}，请检查 Excel 文件！")
