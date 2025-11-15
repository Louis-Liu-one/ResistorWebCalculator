'''计算有限电阻网的等效电阻

计算过程中所有电压/电势单位为V，所有电流单位为A，所有电阻单位为Ω。
'''

# gaussian_eqsolver.py
# Copyright (c) 2025 Louis Liu  All rights reserved.


from gaussian_eqsolver import Equation, Equations


class Resistor:
    '''电阻元件类。'''

    def __init__(self, resistance, from_, to):
        '''
        参数：
          resistance (float): 电阻，单位为Ω。
          from_ (WireNode): 电阻一端的导线结点。
          to (WireNode): 电阻另一端的导线结点。
        '''
        self.resistance = resistance
        self.from_, self.to = from_, to
        from_.out_resistors.add(self)
        to.in_resistors.add(self)
        self.voltage = None
        self.current = None


class WireNode:
    '''导线结点类。'''

    def __init__(self):
        self.in_resistors = set()   # 入边电阻
        self.out_resistors = set()  # 出边电阻
        self.potential = None       # 电势

    def calc_potential(self):
        '''递归计算该结点电势，返回所有自身生成与前继节点的二类方程组成的列表。'''
        if self.potential is not None:
            return []  # 曾经计算过，不再反向搜索
        equations = []
        potentials = []
        for resistor in self.in_resistors:  # 反向搜索
            equations += resistor.from_.calc_potential()  # 继承前继节点的二类方程，向下传递
            potentials.append(  # 计算自身电势
                resistor.from_.potential + resistor.voltage)
            if len(potentials) > 1:
                equations.append(potentials[0] - potentials.pop())  # 产生二类方程
        self.potential = potentials[0]
        return equations


class ResistorWeb:
    '''电阻网类。'''

    def __init__(self, resistors, wire_nodes, anode, cathode, voltage=5):
        '''
        参数：
          resistors (list[Resistor]): 电阻网中所有电阻。
          wire_nodes (set[WireNode]): 除源汇点外所有导线结点。
          anode (WireNode): 源点。
          cathode (WireNode): 汇点。
          voltage (float): 电阻网两端电压。
        '''
        self.resistors = list(resistors)
        self.wire_nodes = set(wire_nodes)
        self.unknown_count = len(resistors)  # 未知数（电流）数量
        self.anode, self.cathode = anode, cathode
        anode.potential = Equation([0] * self.unknown_count)  # 预存源点电势为0V
        self.voltage = voltage
        for i in range(len(resistors)):
            # 预存每个电阻两端电压与通过其电流，用未知数的线性组合表示
            self.resistors[i].voltage = Equation([0] * self.unknown_count)
            self.resistors[i].current = Equation([0] * self.unknown_count)
            self.resistors[i].voltage[i] = self.resistors[i].resistance
            self.resistors[i].current[i] = 1

    def get_equations(self):
        '''生成一类和二类方程，返回 Equations 对象。'''
        equations = [sum(
            [resistor.current for resistor in wire_node.in_resistors],   # 所有入边电流之和
            start=Equation([0] * self.unknown_count)) - sum(
            [resistor.current for resistor in wire_node.out_resistors],  # 所有出边电流之和
            start=Equation([0] * self.unknown_count))
            for wire_node in self.wire_nodes] \
            + self.cathode.calc_potential()  # 一类方程与二类方程之和
        equations.append(Equation(  # 再添加一个方程表示汇点电势等于电阻网两端电压
            self.cathode.potential.coefficients, self.voltage))
        return Equations(equations)
