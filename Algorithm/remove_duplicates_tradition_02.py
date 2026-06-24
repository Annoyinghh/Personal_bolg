class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        # 1. 这种题一定要处理特殊情况：如果数组是空的，长度就是 0
        if not nums:
            return 0
        # 1. 先拿到去重后的数字，并排好序（保证顺序不乱）
        # sorted() 会返回一个排好序的新列表
        unique_elements = sorted(list(set(nums)))
        # 2. 拿到这个新列表的长度 
        for i in range(len(unique_elements)):
            nums[i] = unique_elements[i]
        # 3. 返回长度 k
        return len(unique_elements)
       