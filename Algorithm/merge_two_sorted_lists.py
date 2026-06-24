# 顺手存一下这个定义，面试时有时需要你自己写出来
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        # 1. 创建一个虚拟的头节点（哑节点），它就像是一个临时定居点
        dummy = ListNode(0)
        # 2. 派一个小兵 curr，现在它站在虚拟头节点上
        curr = dummy
        
        # 3. 只要两条链表都还没走到头，就继续比
        while list1 and list2:
            if list1.val < list2.val:
                # 如果 list1 的数字小，小兵的下一个就指向 list1
                curr.next = list1
                # list1 往后挪一位
                list1 = list1.next
            else:
                # 否则，小兵的下一个指向 list2
                curr.next = list2
                # list2 往后挪一位
                list2 = list2.next
            
            # 小兵自己也往前走一步，走到刚才接好的新节点上
            curr = curr.next
            
        # 4. 循环结束了，说明有一条链表空了
        # 把还没空的那一条直接接到尾巴上
        curr.next = list1 if list1 else list2
        
        # 5. 返回虚拟头节点的下一个。为什么？
        # 因为 dummy 本身是我们临时造的 0，dummy.next 才是真正的第一个宝藏。
        return dummy.next