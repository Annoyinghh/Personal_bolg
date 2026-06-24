class Solution:
    def isValid(self, s: str) -> bool:
        # 1. 建立一个“配对字典”，方便查找
        # 键（Key）是右括号，值（Value）是对应的左括号
        mapping = {')': '(', '}': '{', ']': '['}
        
        # 2. 准备一个栈（在 Python 里用普通的列表 [] 即可）
        stack = []
        
        # 3. 挨个看字符串里的每一个括号
        for char in s:
            # 如果这个字符是字典里的“键”（即它是右括号）
            if char in mapping:
                # 从栈顶弹出一个元素
                # 如果栈是空的，我们随便给个特殊符号 '#' 代表匹配失败
                top_element = stack.pop() if stack else '#'
                
                # 看看弹出来的左括号，是不是这个右括号对应的那个？
                if mapping[char] != top_element:
                    return False
            else:
                # 如果是左括号，就把它“压栈”存起来
                stack.append(char)
        
        # 4. 最后检查栈是否为空
        # 如果 stack 为空，not stack 就是 True，表示全部匹配成功
        return not stack