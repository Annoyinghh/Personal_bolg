class Solution:
    def romanToInt(self, s: str) -> int:
        # 1. 依然需要这个“价格表”
        d = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
        
        total = 0
        last_val = 0  # 记录我右手边刚看过的那个数字
        
        # 2. 倒着遍历字符串：利用 Python 的 reversed() 函数
        for char in reversed(s):
            current_val = d[char]
            
            # 3. 核心逻辑：
            # 如果当前的数比右边看过的数小，说明它是类似 IV 或 IX 这种“左减”的情况
            if current_val < last_val:
                total -= current_val
            else:
                # 否则，就是正常的“加法”情况
                total += current_val
            
            # 4. 更新“上一个看过的数”，为下一次循环做准备
            last_val = current_val
            
        return total