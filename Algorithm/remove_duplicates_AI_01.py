class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        # 1. 这种题一定要处理特殊情况：如果数组是空的，长度就是 0
        if not nums:
            return 0
        # 2. 初始化“管理员” slow
        # 第一个元素（nums[0]）肯定是不重复的，所以管理员从 0 开始
        slow = 0

        # 3. “侦察兵” fast 从第 2 个元素（索引 1）开始扫到最后
        for fast in range(1,len(nums)):

            # 4. 如果侦察兵发现了新面孔（和管理员指着的值不一样）
            if nums[fast] != nums[slow]:
                # 管理员往前挪一个坑，准备接收新面孔
                slow += 1
                # 把侦察兵发现的值，填进管理员新挪出来的这个坑里
                nums[slow] = nums [fast]
            
        # 5. 最后返回唯一元素的个数
        # 因为索引是从 0 开始的，所以个数就是 slow + 1
        return slow + 1