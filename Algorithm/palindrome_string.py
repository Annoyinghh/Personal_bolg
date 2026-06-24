class Solution:
    def isPalindrome(self, x: int) -> bool:
        # 1. 如果是负数，绝对不可能是回文（因为带个负号 '-'）
        if x < 0:
            return False
        # 2. 把数字转成字符串
        s = str(x)

        # 3.翻转字符串
        # [::-1]    是 Python 的神技，意思是从后往前把字符串倒过来
        return s == s[::-1]
