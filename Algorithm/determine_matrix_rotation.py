# class Solution:
#     def findRotation(self, mat: List[List[int]], target: List[List[int]]) -> bool:
#         # 1. 矩阵旋转 4 次就会回到原点，所以我们最多试 4 次
#         for _ in range(4):

#             # 2. 判断当前的 mat 是否等于 target
#             # 在 Python 中，可以直接用 == 比较两个嵌套列表，非常方便
#             if mat == target:
#                 return True

#             # 3. 如果不等，就把 mat 顺时针旋转 90 度
#             # 这里的逻辑是：先 [::-1] 上下翻转，再 zip(*) 转置
#             mat = [list(row) for row in zip(*mat[::-1])]
#         # 4. 如果转了 4 圈都没对上，说明不可能相等
#         return False
def print_matrix(name, matrix):
    """一个用来漂亮地打印矩阵的小助手"""
    print(f"--- {name} ---")
    for row in matrix:
        print(row)
    print()

def rotate_demo():
    # 准备一个 2x2 的原始矩阵
    mat = [
        [1, 2],
        [3, 4]
    ]
    
    print_matrix("0. 原始矩阵 (Original)", mat)
    
    n = len(mat)

    # --- 第一步：上下翻转 (Vertical Flip) ---
    # 这一步把第一行 [1, 2] 和最后一行 [3, 4] 互换
    for i in range(n // 2):
        print(f"正在交换第 {i} 行和第 {n-1-i} 行...")
        mat[i], mat[n-1-i] = mat[n-1-i], mat[i]
        
    print_matrix("1. 上下翻转后 (After Vertical Flip)", mat)

    # --- 第二步：对角线翻转 (Transpose / 转置) ---
    # 这一步把右上角的数字和左下角的数字互换
    # 在 2x2 矩阵里，只有 (0, 1) 的 '4' 和 (1, 0) 的 '1' 需要换
    for i in range(n):
        for j in range(i + 1, n):
            print(f"正在交换坐标 ({i}, {j}) 的值 {mat[i][j]} 和坐标 ({j}, {i}) 的值 {mat[j][i]}...")
            mat[i][j], mat[j][i] = mat[j][i], mat[i][j]
            
    print_matrix("2. 对角线翻转后（最终旋转结果）", mat)

# 运行演示
rotate_demo()