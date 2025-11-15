'''Gaussian 消去法解线性方程组

Gaussian 消去法将线性方程组表示为如下矩阵形式：

⎛ -1  0  1  0  1 ╎  0 ⎞
⎜  0  1  0 -1  1 ╎  0 ⎟
⎜  2 -1  0  0  1 ╎  0 ⎟  (1)
⎜  2 -1  1 -2  0 ╎  0 ⎟
⎝  2  0  1  0  0 ╎  7 ⎠

其中每行代表一个方程，虚线左侧是未知数各项系数，右侧是该方程常数项。
(1)相当于如下线性方程组：

⎧  x₃ + x₅ = x₁
⎪  x₂ + x₅ = x₄
⎨ 2x₁ + x₅ = x₂         (2)
⎪ 2x₁ + x₃ = x₂ + 2x₄
⎩ 2x₁ + x₃ = 7

由(2)中方程的变换可以解得

x₁ = x₄ = 2, x₂ = x₃ = 3, x₅ = -1  (3)

可以注意到，解方程的过程中有两种操作：
1. 将两不等价或矛盾的方程相加/减得到一个新方程；
2. 将一方程乘/除以某非0常数得到一个新方程。
这两种操作均能在矩阵中复刻，分别为：
1. 将矩阵某行的各项加上/减去矩阵另一行的对应项；
2. 将矩阵某行的各项乘/除以某一常数。

当矩阵通过若干次操作1/2后变成如下形式时，方程组便解出：

⎛  1  0  0  0  0 ╎  2 ⎞
⎜  0  1  0  0  0 ╎  3 ⎟
⎜  0  0  1  0  0 ╎  3 ⎟  (4)
⎜  0  0  0  1  0 ╎  2 ⎟
⎝  0  0  0  0  1 ╎ -1 ⎠

此时矩阵虚线左侧仅有0或1，每行的虚线左侧有且仅有一个1，且虚线左侧的每列有且仅有一个1。
这样，根据每行中1的位置和该行的常数项，就可以直接读出未知数的解。
由从(1)进行若干次操作1/2后得到的(4)中可以读出原方程组(2)的解(3)。

具体如何将矩阵变为(4)的形式参见`Equations.solve()`。
'''

# gaussian_eqsolver.py
# Copyright (c) 2025 Louis Liu  All rights reserved.


class Equation:
    '''形如 ∑ₖ Cₖ⋅xₖ = C 的线性方程。'''

    def __init__(self, coefficients, constant=0):
        '''
        初始化形如 ∑ₖ Cₖ⋅xₖ = C 的方程。
        参数：
          coefficients (list[float]): 线性方程各未知数之系数，即 {Cₖ}。
          constant (float): 线性方程之常数项，即 C。
        '''
        self.coefficients = list(coefficients)
        self.unknown_count = len(coefficients)  # 未知数数量
        self.constant = constant

    def __getitem__(self, i):
        '''获取第`i`个未知数之系数。'''
        return self.coefficients[i]

    def __setitem__(self, i, val):
        '''将第`i`个未知数之系数设置为`val`。'''
        self.coefficients[i] = val

    def __add__(self, equation):
        '''
        执行操作1，将自身与另一线性方程相加。
        另一方程之未知数数量必须与自身相同。
        '''
        return Equation([
            self[i] + equation[i] for i in range(self.unknown_count)],
            self.constant + equation.constant)

    def __sub__(self, equation):
        '''
        执行操作1，将自身与另一线性方程相减。
        另一方程之未知数数量必须与自身相同。
        '''
        return Equation([
            self[i] - equation[i] for i in range(self.unknown_count)],
            self.constant - equation.constant)

    def evaluate(self, values):
        '''
        将`values`（v）作为未知数代入左边计算，即计算 ∑ₖ Cₖ⋅vₖ。
        `values`必须是包含数的可迭代对象，且`len(values)`必须与自身未知数数量相同。
        '''
        return sum([self[i] * values[i] for i in range(self.unknown_count)])

    def fma(self, equation, multiplier=1):
        '''
        先执行操作2，将`equation`与`multiplier`相乘；
        再执行操作1，将自身加上上一步计算得的积。
        `equation`之未知数数量必须与自身相同。
        '''
        self.constant += multiplier * equation.constant
        self.coefficients = [
            self[i] + multiplier * equation[i]
            for i in range(self.unknown_count)]

    def div2one(self, i):
        '''
        若第`i`项系数非0，则使自身所有项系数和常数项除以之使得第`i`项系数变为1。
        '''
        if self[i]:
            self.constant /= self[i]
            self.coefficients = [
                coefficient / self[i] for coefficient in self.coefficients]


class Equations:
    '''线性方程组。'''

    def __init__(self, equations):
        '''
        参数：
          equations (list[Equation]): 线性方程列表。
            列表中每个方程之未知数数量必须与方程数量相同。
            线性方程组当且仅当不存在冗余或矛盾的方程，且方程数量恰好等于未知数数量时有解。
        '''
        self.equations = list(equations)
        self.unknown_count = len(equations)  # 未知数数量

    def _solve_column(self, column, row2one):
        '''
        完成`self.solve()`求解过程中的第 3、4 步。
        参数：
          column (int): 当前 column；
          row2one (int): 第 2 步中选中的行的行号。
        '''
        seed = self.equations[row2one]
        seed.div2one(column)  # 第 3 步
        for row in range(self.unknown_count):  # 第 4 步
            if row != row2one and self.equations[row][column]:
                self.equations[row].fma(seed, -self.equations[row][column])

    def solve(self):
        '''
        求解线性方程组，返回包含数的列表表示方程组的解。
        线性方程组中可能存在冗余方程，即这一方程可由其余方程推知。
        去除所有冗余方程后：
        若方程组存在矛盾方程，则方程组无解；
        若方程组不存在矛盾方程：
        1. 方程数量恰等于未知数数量，则方程组有唯一解，此时本方法能工作；
        2. 方程数量小于未知数数量，则方程组有无穷组解；
        3. 方程数量大于未知数数量，则方程组无解。

        将方程组表示为矩阵后，Gaussian 消去法求解过程如下：
        1. 令 column = 1，row_unused = {1, 2, ..., self.unknown_count}；
        2. 找到矩阵中的一行，使得其第 column 列非0，且其前 column - 1 列均为0；
           显然 row_unused 中所有的矩阵行都满足前 column - 1 列均为0，
           为提高效率，在 row_unused 中查找第 column 列非0的行即可；
        3. 将此行除以其第 column 列的系数，
           使得其第 column 列为1（参见`Equation.div2one()`）；
        4. 将其余行各自减去此行乘以某常数，使得其余所有行的第 column 列为0；
        5. 将第 2 步中选中的行从 row_unused 中去除，递增 column；
        6. 若 row_unused 非空，则返回第 2 步，否则完成求解；
        7. 最后，根据求解完成的矩阵即可知道方程组的解。
        '''
        # 由于索引从0开始，如下实现可能与上述描述略有出入
        row_unused = set(range(self.unknown_count))
        solution_map = [None] * self.unknown_count  # 利用此列表完成第 7 步
        for column in range(self.unknown_count):
            for row in row_unused:  # 第 2 步
                if self.equations[row][column]:
                    self._solve_column(column, row)  # 第 3、4 步
                    # 第 column 个未知数的解将会是第 row 行的常数项
                    solution_map[column] = row  # 第 5 步
                    row_unused.remove(row)
                    break
        return [
            self.equations[solution_map[column]].constant
            for column in range(self.unknown_count)]  # 第 7 步


def _test():
    equations = Equations([
        Equation([-1, 0, 1, 0, 1]),
        Equation([0, 1, 0, -1, 1]),
        Equation([2, -1, 0, 0, 1]),
        Equation([2, -1, 1, -2, 0]),
        Equation([2, 0, 1, 0, 0], 7),
        ])
    print('Solution:', equations.solve())


if __name__ == '__main__':
    _test()
