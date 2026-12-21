"""按字典序对互不相同的元素组成的排列进行加减。"""

from bisect import bisect_left
from math import factorial
from operator import gt, lt


class _FenwickTree:
    """用树状数组维护可用元素。下标从 1 开始，各位置的频次是 0 或 1。

    tree[i] 记录的是一段区间的频次之和。例如 4 个位置都可用时，
    tree[1:] 为 [1, 2, 1, 4]。取走第 2 个元素后，位置 1、3、4 仍可用。

    >>> tree = _FenwickTree(4)
    >>> for pos in range(1, 5):
    ...     tree.add(pos, 1)
    >>> tree.add(2, -1)
    >>> tree.prefix_sum(3)
    2
    >>> tree.kth(3)
    4
    """

    def __init__(self, size: int):
        self.size = size
        self.tree = [0] * (size + 1)

    def add(self, i: int, delta: int) -> None:
        """修改位置 i 的频次，向上更新所有包含它的区间。"""
        if not 1 <= i <= self.size:  # lowbit(0) 为 0，从 0 开始会陷入死循环。
            raise IndexError("树状数组的下标必须在 1 到 size 之间")
        while i <= self.size:
            self.tree[i] += delta
            i += i & -i

    def prefix_sum(self, i: int) -> int:
        """统计位置 1 到 i 的元素个数。i 为 0 时得到空前缀的和。"""
        total = 0
        while i > 0:
            # lowbit(i) = i & -i，节点 i 覆盖以 i 结尾的 lowbit(i) 个位置。
            total += self.tree[i]
            i -= i & -i
        return total

    def kth(self, k: int) -> int:
        """返回第 k 个可用元素的位置，要求 1 <= k <= 当前元素总数。

        从高位到低位尝试跳过整段，寻找前缀和小于原始 k 的最大位置。
        每次跳过一段，就从 k 里扣除这段的元素数，最后的下一位即答案。
        """
        pos = 0
        step = 1 << (self.size.bit_length() - 1)  # 不超过 size 的最大 2 的幂
        while step:
            nxt = pos + step
            # pos 是 2*step 的倍数，tree[nxt] 恰好覆盖 (pos, nxt]。
            if nxt <= self.size and self.tree[nxt] < k:
                k -= self.tree[nxt]
                pos = nxt
            step >>= 1
        return pos + 1


class PermutationNum:
    """加减整数得到新排列，越界时停在最小或最大排列。

    >>> p = PermutationNum([5, 1, 3, 4, 2])
    >>> (p + 7).pmn
    [5, 2, 4, 1, 3]
    >>> (p + 7 - 7).pmn
    [5, 1, 3, 4, 2]
    """

    def __init__(self, pmn_list: list):
        self._pmn = tuple(pmn_list)
        if len(set(self._pmn)) != len(self._pmn):
            raise ValueError("排列元素不能重复")

    @property
    def pmn(self) -> list:
        """返回副本，防止外部修改破坏排列的唯一性。"""
        return list(self._pmn)

    def __len__(self) -> int:
        return len(self._pmn)

    def __str__(self) -> str:
        return str(self.pmn)

    @staticmethod
    def A(n: int) -> int:
        """n 个不同元素的全排列数。"""
        return factorial(n)

    def __add__(self, add_num: int):
        if not isinstance(add_num, int):
            return NotImplemented

        # 在副本上操作。相邻排列只需交换和反转，跨多步才需要计算编号。
        values = self.pmn
        if abs(add_num) == 1:
            self._step(values, forward=add_num > 0)
        elif add_num:
            self._jump(values, add_num)
        return PermutationNum(values)

    def __sub__(self, sub_num: int):
        if not isinstance(sub_num, int):
            return NotImplemented
        # 减法转为负偏移，借位由 _jump 中的 divmod 统一处理。
        return self + (-sub_num)

    @staticmethod
    def _step(values: list, forward: bool) -> bool:
        """原地求相邻排列。已在边界时保留原值并返回 False。"""
        before = lt if forward else gt
        # 从右向左找到第一个能改变的位置，其右侧已经单调。
        i = len(values) - 2
        while i >= 0 and not before(values[i], values[i + 1]):
            i -= 1
        if i < 0:
            return False

        j = len(values) - 1
        while not before(values[i], values[j]):
            j -= 1
        values[i], values[j] = values[j], values[i]

        # 交换后后缀仍然单调，反转即可，无需重新排序。
        left, right = i + 1, len(values) - 1
        while left < right:
            values[left], values[right] = values[right], values[left]
            left += 1
            right -= 1
        return True

    @staticmethod
    def _jump(values: list, offset: int) -> None:
        """用树状数组完成康托编码和解码，在阶乘进制下直接加减。

        固定前缀后，末尾 m 个元素的 m! 种排列在字典序中连续出现。
        取最小的 m 使 m! > |offset|，目标最多只会跨到相邻的一组。
        例如 [5, 1, 3, 4, 2] 加 7，只需给后 4 个元素建树。
        """
        distance = abs(offset)
        block_size = 1
        for width in range(1, len(values) + 1):
            block_size *= width
            if block_size > distance:
                break
        else:
            # 偏移量达到或超过全部排列数，必然越界。
            values.sort(reverse=offset > 0)
            return

        # 离散化。即使原值是负数或不连续，排序后的位置也恰好是 1 到 width。
        ordered = sorted(values[-width:])
        available = _FenwickTree(width)
        digits = []
        carry = offset
        for base in range(1, width + 1):
            # 从右往左扫描，树中只有当前位右侧的元素。
            # 比当前值小的元素有 prefix_sum(pos - 1) 个，即本位的康托编码。
            pos = bisect_left(ordered, values[-base]) + 1
            digit = available.prefix_sum(pos - 1)
            available.add(pos, 1)

            # 从右数第 base 位的权重是 (base-1)!，满 base 进一。
            # divmod(-7, 2) 得 (-4, 1)，负偏移的借位也能得到合法余数。
            carry, digit = divmod(digit + carry, base)
            digits.append(digit)

        if carry:
            # 非零 carry 只能是 +1 或 -1。先到本组末项（或首项），再跨一步。
            # 例：[1, 4, 3, 2] + 2，后三位编号 5 + 2 = 1×3! + 1，
            # 跨到 [2, 1, 3, 4] 所在组后，按余数 1 解码，得到 [2, 1, 4, 3]。
            forward = carry > 0
            values[-width:] = ordered[::-1] if forward else ordered
            if not PermutationNum._step(values, forward):
                return
            # 新组的可选元素可能改变，但树中所有位置的频次仍然都是 1。
            ordered = values[-width:]  # 下一组首项的后缀升序，上一组末项的后缀降序。
            if not forward:
                ordered.reverse()

        # 编码从低位到高位存放。逆序读出，每次选剩余元素中第 digit+1 小的值。
        # 例中 [1, 3, 4, 2] 的编号从 3 变到 10，新编码 [1, 2, 0, 0]
        # 依次选第 2、3、1、1 小的值，得到 [2, 4, 1, 3]。
        for i, digit in enumerate(reversed(digits), start=len(values) - width):
            pos = available.kth(digit + 1)
            values[i] = ordered[pos - 1]
            available.add(pos, -1)


if __name__ == "__main__":
    numbers = [2, 3, 4, 10]
    count = PermutationNum.A(len(numbers))
    for direction in (1, -1):
        if direction == -1:
            print()
        current = PermutationNum(sorted(numbers, reverse=direction < 0))
        print(current)
        for _ in range(1, count):
            current += direction
            print(current)
