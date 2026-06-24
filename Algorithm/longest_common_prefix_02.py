class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        res = ""
        # zip(*strs) 会把 ["flower", "flow", "flight"] 变成：
        # ('f', 'f', 'f'), ('l', 'l', 'l'), ('o', 'o', 'i')...
        for column in zip(*strs):
            # set() 会去重。如果这一列所有字符都一样，set 的长度就是 1
            if len(set(column)) == 1:
                res += column[0]
            else:
                break
        return res