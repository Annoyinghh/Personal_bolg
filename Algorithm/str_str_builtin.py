# class Solution:
#     def strStr(self, haystack: str, needle: str) -> int:
#         # find() 函数如果找到了，返回第一个下标；没找到，直接返回 -1
#         return haystack.find(needle)
# Python 官方“外挂”法

#滑动窗口（切片法）
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        n = len(haystack)
        m = len(needle)
        
        # 1. 如果 needle 比 haystack 还长，肯定找不到
        if m > n:
            return -1
        
        # 2. 开始滑动窗口
        # 为什么是 n - m + 1？
        # 比如 haystack 长度 5，needle 长度 2，我们最后一次切片只能从下标 3 开始（切 3,4）
        for i in range(n - m + 1):
            
            # 3. 切片操作：取出从 i 开始，长度为 m 的字符串
            # [i : i + m] 意思是“从 i 到 i+m（不含 i+m）”
            if haystack[i : i + m] == needle:
                return i
                
        # 4. 循环结束都没找到
        return -1 