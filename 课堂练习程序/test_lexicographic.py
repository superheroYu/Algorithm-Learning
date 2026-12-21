"""对照 itertools 的字典序，检查排列与组合优化版的加减运算。"""

import math
import unittest
from itertools import combinations, permutations

if __package__:
    from .全排列加减问题_优化版 import PermutationNum
    from .组合数加减问题_优化版 import CombinationNum
else:
    from 全排列加减问题_优化版 import PermutationNum
    from 组合数加减问题_优化版 import CombinationNum


class LexicographicTests(unittest.TestCase):
    def check_moves(self, sequences, create, field):
        states = list(map(list, sequences))
        last = len(states) - 1
        for i, state in enumerate(states):
            obj = create(state.copy())
            for step in (-7, -2, -1, 0, 1, 2, 7):
                with self.subTest(state=state, step=step):
                    forward = min(last, max(0, i + step))
                    backward = min(last, max(0, i - step))
                    self.assertEqual(getattr(obj + step, field), states[forward])
                    self.assertEqual(getattr(obj - step, field), states[backward])
            self.assertEqual(getattr(obj, field), state)

    def test_permutations(self):
        values = [-4, 0, 2, 5, 11]
        for n in range(len(values) + 1):
            self.check_moves(permutations(values[:n]), PermutationNum, "pmn")

    def test_permutation_long_carry_and_borrow(self):
        # 固定前缀，后 65 位从首元素最小时的最后一项，跨到次小时的第二项。
        prefix = [21, -7, 3, 17]
        suffix = list(range(-64, 65, 2))
        before = prefix + [suffix[0], *reversed(suffix[1:])]
        after = prefix + [suffix[1], suffix[0], *suffix[2:]]
        after[-2:] = after[-2:][::-1]
        p = PermutationNum(before)
        self.assertEqual((p + 2).pmn, after)
        self.assertEqual((p + 2 - 2).pmn, before)

    def test_permutation_exact_boundaries(self):
        # 首尾距离为 n! - 1，检查恰好到达、越过一步和还差一步。
        first = PermutationNum(list(range(23)))
        last = PermutationNum(first.pmn[::-1])
        distance = math.factorial(len(first)) - 1
        for step in (distance, distance + 1):
            self.assertEqual((first + step).pmn, last.pmn)
            self.assertEqual((last - step).pmn, first.pmn)
        self.assertEqual((first + (distance - 1)).pmn, last.pmn[:-2] + [0, 1])
        self.assertEqual((last - (distance - 1)).pmn, first.pmn[:-2] + [22, 21])

    def test_combinations(self):
        # 区间包含负数，每种长度都检查空选和全选。
        for n in range(1, 8):
            bounds = [-3, n - 4]
            for m in range(n + 1):
                states = combinations(range(-3, n - 3), m)
                self.check_moves(states, lambda s: CombinationNum(s, bounds), "cbn")

    def test_large_steps(self):
        # 跳过首元素为 0 的全部结果，恰好到达首元素为 1 的第一项。
        p = PermutationNum(list(range(20)))
        q = p + math.factorial(19)
        self.assertEqual(q.pmn, [1, 0, *range(2, 20)])
        self.assertEqual((q - math.factorial(19)).pmn, p.pmn)
        self.assertEqual((q + 10**100).pmn, list(reversed(range(20))))

        c = CombinationNum(list(range(30)), [0, 59])
        d = c + math.comb(59, 29)
        self.assertEqual(d.cbn, list(range(1, 31)))
        self.assertEqual((d - math.comb(59, 29)).cbn, c.cbn)
        self.assertEqual((d - 10**100).cbn, c.cbn)

    def test_exact_counts(self):
        self.assertEqual(PermutationNum.A(0), 1)
        self.assertEqual(PermutationNum.A(20), math.factorial(20))
        for n, m in [(0, 0), (3, 4), (57, 25), (1100, 550)]:
            self.assertEqual(CombinationNum.C(n, m), math.comb(n, m))

    def test_input_isolation(self):
        values, bounds = [1, 2], [1, 4]
        p = PermutationNum(values)
        c = CombinationNum(values, bounds)
        values.reverse()
        bounds[1] = 2
        p.pmn.reverse()
        c.cbn.clear()
        c.range[1] = 2
        self.assertEqual(p.pmn, [1, 2])
        self.assertEqual(c.cbn, [1, 2])
        self.assertEqual(c.range, [1, 4])
        self.assertEqual((c + 1).cbn, [1, 3])

    def test_invalid_inputs(self):
        self.assertRaises(ValueError, PermutationNum, [1, 1])
        self.assertRaises(ValueError, PermutationNum.A, -1)
        self.assertRaises(ValueError, CombinationNum.C, 3, -1)
        self.assertRaises(ValueError, CombinationNum, [], [2, 1])
        self.assertRaises(ValueError, CombinationNum, [], [1])
        self.assertRaises(TypeError, CombinationNum, [1.5], [1, 2])
        self.assertRaises(TypeError, CombinationNum, [1], [1, 2.5])
        for values in ([1, 1], [2, 1], [0, 1], [2, 4], [1, 2, 3, 4]):
            self.assertRaises(ValueError, CombinationNum, values, [1, 3])
        for obj in (PermutationNum([1, 2]), CombinationNum([1], [1, 2])):
            with self.assertRaises(TypeError):
                obj + 1.5
            with self.assertRaises(TypeError):
                obj - "1"


if __name__ == "__main__":
    unittest.main()
