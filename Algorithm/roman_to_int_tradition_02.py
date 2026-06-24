class Solution:
    def romanToInt(self, s: str) -> int:
        # 1. 准备字典
        roman_map = {'I':1, 'V':5, 'X':10, 'L':50, 'C':100, 'D':500, 'M':1000}
        
        total = 0 # 用来存最后的结果
        n = len(s) # 字符串的总长度
        
        # 2. 遍历字符串的每一个索引 i
        for i in range(n):
            # 获取当前字符代表的数值
            current_val = roman_map[s[i]]
            
            # 3. 关键判断：
            # 如果后面还有字符 (i < n - 1)，并且当前的数比后面的数小
            if i < n - 1 and current_val < roman_map[s[i+1]]:
                # 这种特殊情况要减去当前数。比如 IV 里的 I
                total -= current_val
            else:
                # 正常情况：加上当前数
                total += current_val
                
        return total