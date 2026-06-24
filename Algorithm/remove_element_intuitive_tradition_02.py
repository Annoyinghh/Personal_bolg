class Solution:
    def removeElement(self, nums: List[int], val: int) -> int:
        # 1. 因为我们要手动控制“走到哪了”，所以用 while 循环比 for 循环更好控制
        i = 0
        
        # 2. 只要 i 还没超出当前数组的长度，就继续检查
        while i < len(nums):
            
            # 3. 检查当前这个数字是不是我们要找的 val
            if nums[i] == val:
                # 【关键修正】：如果你发现这个数要删掉
                # 使用 pop(i) 或者 del nums[i] 来删掉“下标为 i”的这个坑位
                nums.pop(i)
                
                # 注意！！这里千万不要写 i += 1
                # 因为当你删掉当前数字后，后面的数字会自动“往前跳”一格补位
                # 所以下一轮循环，我们依然要检查当前的这个 i 位置
            else:
                # 只有当这个数字“不是” val 时，我们才放心地把 i 往后挪一位
                i += 1
        
        # 4. 最后，题目要求返回剩下的数字个数，也就是数组现在的长度
        return len(nums)