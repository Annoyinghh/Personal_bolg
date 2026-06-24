class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        # 1. 准备一个“记事本”
        # key（键）存数字的值，value（值）存这个数字在数组里的下标
        hashmap = {}
        # 2. 像走红地毯一样，挨个走过数组里的每一个数
        # i 是下标（第几个），n 是具体的数字
        for i, n in enumerate(nums):

            # 3. 计算：为了达到 target，我还需要多少？
            need = target - n

            # 4. 查记事本：那个 need 在不在本子上？
            if need in hashmap:
                # 如果在，返回【本子里记的那个下标，我现在的下标】
                return [hashmap[need], i]
            # 5. 如果不在，把我自己手里拿的数字和下标写在本子上
            hashmap[n] = i
