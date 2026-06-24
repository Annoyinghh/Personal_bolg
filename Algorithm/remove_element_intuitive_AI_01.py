class Solution:
    def removeElement(self, nums: List[int], val: int) -> int:
        # 1. 管理员从 0 号位开始待命
        slow = 0
        # 2. 侦察兵从 0 号位开始扫描
        for fast in range(len(nums)):

            # 3. 关键：如果这个数不是我们要删掉的 val
            if nums[fast] != val:
                # 管理员往前挪一个坑，准备接收新面孔
                nums[slow] = nums[fast]
                slow += 1
        # 4. 最后返回唯一元素的个数
        # 因为索引是从 0 开始的，所以个数就是 slow + 1
        return slow + 1