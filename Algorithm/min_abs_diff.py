class Solution:
    def minAbsDiff(self,grid:list[list[int]],k : int )->list[list[int]]:
        # len(grid) 是获取矩阵有多少行
        m = len(grid)
        # len(grid[0]) 是获取第一行有多少个元素，也就是矩阵有多少列
        n = len(grid[0])
         
        # 我们要返回的结果矩阵的大小。
        # 为什么是 m - k + 1？你可以想象一个 3x3 的格子，选 2x2 的子块，
        # 只能往右挪 2 次，往下挪 2 次，所以结果是 (3-2+1) = 2。

        # 1. 初始化结果矩阵，大小为 (m-k+1) x (n-k+1)
        res_m,res_n =m - k +1,n - k + 1
        # 这行代码是 Python 特有的“列表推导式”，意思是：
        # 创建一个 res_m 行、res_n 列的矩阵，初始值全是 0。
        ans = [[0] * res_n for _ in range (res_m)]

        # i 代表子矩阵左上角的“行”坐标
        for i in range(res_m):
            # j 代表子矩阵左上角的“列”坐标
            for j in range(res_n):
            # 每一个 (i, j) 都确定了一个新的 k x k 子矩阵
            # 比如 i=0, j=0, k=2，那这个矩阵就是从 (0,0) 到 (1,1)
# set() 叫“集合”。它的特点是：丢进去重复的东西，它只存一份。
            # 题目要求“不同值”，用集合最方便。
                distinct_values = set()
                # 从 i 开始，往下数 k 行
                for r in range (i,i+k):
                    # 从 j 开始，往右数 k 列
                    for c in range(j,j+k):
                    # 把格子里的数字 grid[r][c] 丢进集合里
                        distinct_values.add(grid[r][c])
# 如果集合里只有 1 个数字（或者没数字），说明大家全长得一样
                if len(distinct_values) < 2:
                    ans[i][j] = 0 # 题目说了，全相同答案就是 0
                    continue # 跳过剩下的步骤，去看下一个子矩阵
                # 为了找最小差，我们先把集合转成列表，然后“从小到大排序”
                # 排序后，挨在一起的两个数，差距才可能是最小的！
                sorted_vals = sorted(list(distinct_values))

                # 初始化一个“无穷大”的数，用来存最小差
                min_diff = float('inf')
            # 遍历排序后的列表，对比“左邻右舍”
            # len(sorted_vals) - 1 是因为如果有 3 个数，只要比 2 次
                for idx in range(len(sorted_vals) - 1):
                    # 用右边的数减去左边的数
                    diff = sorted_vals[idx + 1] - sorted_vals[idx]
                    # 如果这次算的差比之前存的 min_diff 还要小，就更新它
                    if diff < min_diff:
                        min_diff = diff
            # 把最后算出来的最小差，填进我们的结果表格里
                ans[i][j] = min_diff
        return ans

                