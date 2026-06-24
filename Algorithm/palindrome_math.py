class Solution:
    def isPalindrome(self, x: int) -> bool:
        # 负数或者以0结尾（但不是0本身）的数，肯定不是回文
        if x < 0 or (x % 10 == 0 and x != 0 ):
            return False

        original = x
        reversed_num = 0

        while x > 0:
            # 1. 拿到 x 的最后一位数（用取余发取个位）
            digital = x % 10
            # 2. 把这一位拼到新数字的后面
            # 原有的数往左挪一位（乘10），加上刚剥下来的数字
            reversed_num = reversed_num * 10 + digital
            # 3. 把 x 丢掉最后一位（整除 10）
            x = x // 10
            # 最后比较翻转后的数字和原来的数字
        return reversed_num == original