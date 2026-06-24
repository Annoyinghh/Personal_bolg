class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        # 1. 这种题一定要先处理特殊情况：如果数组是空的，直接返回空
        if not strs:
            return ""
        
        # 2. 排序：按字母序排列
        # 比如 ["flower", "flow", "flight"] 排序后变成 ["flight", "flow", "flower"]
        strs.sort()
        
        # 3. 拿出第一个单词和最后一个单词
        first = strs[0]
        last = strs[-1]
        
        # 4. 只要比这两个单词就行了
        res = ""
        # 比较它们的每一位，直到不一样为止
        # min(len(first), len(last)) 是为了防止数过头了（越界）
        for i in range(min(len(first), len(last))):
            if first[i] == last[i]:
                res += first[i]
            else:
                # 只要有一位不一样，后面就不用看了
                break
                
        return res