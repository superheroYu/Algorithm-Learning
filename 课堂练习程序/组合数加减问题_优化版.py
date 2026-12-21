"""按字典序对闭区间内的严格递增整数组合进行加减。"""

from __future__ import annotations

from collections.abc import Sequence
from math import comb


class CombinationNum:
    """加减整数得到新组合，越界时停在最小或最大组合。允许空选和全选。

    >>> c = CombinationNum([2, 3, 4, 5], [2, 7])
    >>> (c + 7).cbn
    [2, 4, 5, 7]
    >>> (c + 7 - 7).cbn
    [2, 3, 4, 5]
    """

    def __init__(self, cbn_list: list[int], num_range: Sequence[int]):
        if len(num_range) != 2:
            raise ValueError("取值范围需要下界和上界")
        low, high = num_range
        if not isinstance(low, int) or not isinstance(high, int):
            raise TypeError("取值范围的上下界必须是整数")
        if low > high:
            raise ValueError("下界不能大于上界")

        values = tuple(cbn_list)
        if len(values) > high - low + 1:
            raise ValueError("组合长度超过了区间大小")
        for i, value in enumerate(values):
            if not isinstance(value, int):
                raise TypeError("组合元素必须是整数")
            if not low <= value <= high:
                raise ValueError("组合元素必须在取值范围内")
            if i > 0 and value <= values[i - 1]:
                raise ValueError("组合元素必须严格递增")
        self._cbn = values
        self._bounds = (low, high)

    @property
    def cbn(self) -> list[int]:
        return list(self._cbn)

    @property
    def range(self) -> list[int]:
        return list(self._bounds)

    def __len__(self) -> int:
        return len(self._cbn)

    def __str__(self) -> str:
        return str(self.cbn)

    @staticmethod
    def C(n: int, m: int) -> int:
        """从 n 个元素中选 m 个的组合数，使用精确整数运算。"""
        return comb(n, m)

    def __add__(self, add_num: int):
        if not isinstance(add_num, int):
            return NotImplemented

        # 在副本上操作。相邻组合只需进位或退位，跨多步才需要计算编号。
        values = self.cbn
        if abs(add_num) == 1:
            self._step(values, forward=add_num > 0)
        elif add_num:
            self._jump(values, add_num)
        return CombinationNum(values, self._bounds)

    def __sub__(self, sub_num: int):
        if not isinstance(sub_num, int):
            return NotImplemented
        return self + (-sub_num)

    def _step(self, values: list[int], forward: bool) -> None:
        """从右向左找可以改变的位，再将后缀填到最小或最大。"""
        low, high = self._bounds
        size = len(values)
        for i in range(size - 1, -1, -1):
            if forward:
                # 右边还要放 size-i-1 个更大的整数，必须为它们留出位置。
                if values[i] == high - (size - i - 1):
                    continue
                values[i] += 1
                for j in range(i + 1, size):
                    values[j] = values[j - 1] + 1
            else:
                lower = low if i == 0 else values[i - 1] + 1
                if values[i] == lower:
                    continue
                values[i] -= 1
                for j in range(i + 1, size):
                    values[j] = high - (size - j - 1)
            return

    def _jump(self, values: list[int], offset: int) -> None:
        """先找出需要改变的最短后缀，再按倒序编号逐位还原。

        固定前缀后，倒序编号等于同一前缀下比当前组合大的组合个数，
        最大组合的编号为 0。沿字典序加 offset 步，编号就减少 offset。

        例如在 [2, 7] 内固定首位 2，后三位共有 C(5, 3) = 10 种。
        [3, 4, 5] 是最小后缀，倒序编号为 9。加 7 后编号为 2，
        对应 [4, 5, 7]。反过来减 7 时，编号从 2 增加到 9。
        """
        low, high = self._bounds
        size = len(values)

        # 从后往前放宽前缀限制。每轮累加后，rank 是目标在当前范围内
        # 的倒序编号，可能暂时越界。偏移只扣一次。
        rank = -offset
        for start in range(size - 1, -1, -1):
            k = size - start
            # 新增的是首个不同位置恰好为 start，且该位更大的组合。
            # 它们的后 k 个数都大于 values[start]，从中任选 k 个即可。
            # 每个更大的组合只有一个首个不同位置，因此不会重复计数。
            rank += comb(high - values[start], k)
            lower = low if start == 0 else values[start - 1] + 1
            # 后 k 位可从 [lower, high] 中选。例中 k = 1、2、3 时，
            # rank 依次为 -5、-2、2，可选组合数依次为 3、6、10。
            if 0 <= rank < comb(high - lower + 1, k):
                break
        else:
            # 连整个区间都容不下目标编号，按偏移方向取最大或最小组合。
            first = high - size + 1 if offset > 0 else low
            values[:] = range(first, first + size)
            return

        for i in range(start, size):
            k = size - i
            # 还要选 k 个数，首位最大为 high-k+1。若首位大于 x，共有
            # F(x) = C(high-x, k) 种。F 随 x 增大而减小，可以二分查找
            # 满足 F(x) <= rank 的最小 x，此时 F(x) <= rank < F(x-1)。
            upper = high - k + 1
            while lower < upper:
                mid = (lower + upper) // 2
                if comb(high - mid, k) > rank:
                    # 仅首位大于 mid 的组合就已包含目标，所以还要往右找。
                    lower = mid + 1
                else:
                    upper = mid
            values[i] = lower
            # 扣除首位更大的组合，只保留首位相同时的倒序编号。
            # 例中选定 4 后，rank 从 2 变成 2 - C(3, 3) = 1。
            rank -= comb(high - lower, k)
            lower += 1  # 下一位必须严格大于刚选定的值。


if __name__ == "__main__":
    bounds = [2, 7]
    first = CombinationNum([2, 3, 4, 5], bounds)
    last = CombinationNum([4, 5, 6, 7], bounds)
    count = CombinationNum.C(bounds[1] - bounds[0] + 1, len(first))
    for current, direction in ((first, 1), (last, -1)):
        if direction == -1:
            print()
        print(current, current)
        for i in range(1, count):
            current += direction
            print(current, current - direction * i)
