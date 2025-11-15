
from resistor_web_calculator import *


def _test1():
    nodea, noded = WireNode(), WireNode()
    nodeb, nodec = WireNode(), WireNode()
    r1 = Resistor(2., nodea, nodeb)
    r2 = Resistor(1., nodea, nodec)
    r3 = Resistor(1., nodeb, noded)
    r4 = Resistor(2., nodec, noded)
    r5 = Resistor(1., nodeb, nodec)
    unknown_count = 5
    voltage = 7.
    web = ResistorWeb(
        [r1, r2, r3, r4, r5], {nodeb, nodec}, nodea, noded, voltage)
    solution = web.get_equations().solve()
    current = sum(
        [resistor.current for resistor in noded.in_resistors],
        start=Equation([0] * unknown_count)).evaluate(solution)
    print('Test Case 1:')
    print('Total Voltage: ', voltage, 'V', sep='')
    print('Total Current: ', current, 'A', sep='')
    print('Equivalent Resistance: ', voltage / current, 'Ω', sep='')
    print()


def _test2():
    nodea, nodeh = WireNode(), WireNode()
    nodeb, nodec, noded = WireNode(), WireNode(), WireNode()
    nodee, nodef, nodeg = WireNode(), WireNode(), WireNode()
    rab, rac, rad = Resistor(6., nodea, nodeb), \
        Resistor(6., nodea, nodec), Resistor(6., nodea, noded)
    rbe, rbf = Resistor(6., nodeb, nodee), Resistor(6., nodeb, nodef)
    rcf, rcg = Resistor(6., nodec, nodef), Resistor(6., nodec, nodeg)
    rdg, rde = Resistor(6., noded, nodeg), Resistor(6., noded, nodee)
    reh, rfh, rgh = Resistor(6., nodee, nodeh), \
        Resistor(6., nodef, nodeh), Resistor(6., nodeg, nodeh)
    unknown_count = 12
    voltage = 5.
    web = ResistorWeb(
        [rab, rac, rad, rbe, rbf, rcf, rcg, rdg, rde, reh, rfh, rgh],
        {nodeb, nodec, noded, nodee, nodef, nodeg}, nodea, nodeh, voltage)
    solution = web.get_equations().solve()
    current = sum(
        [resistor.current for resistor in nodeh.in_resistors],
        start=Equation([0] * unknown_count)).evaluate(solution)
    print('Test Case 2:')
    print('Total Voltage: ', voltage, 'V', sep='')
    print('Total Current: ', current, 'A', sep='')
    print('Equivalent Resistance: ', voltage / current, 'Ω', sep='')
    print()


def _test3():
    nodea, nodeb, nodec, noded, nodee = \
        WireNode(), WireNode(), WireNode(), WireNode(), WireNode()
    r1 = Resistor(2., nodea, nodeb)
    r2 = Resistor(2., nodeb, noded)
    r3 = Resistor(1., nodea, nodec)
    r4 = Resistor(1., nodec, noded)
    r5 = Resistor(1., nodeb, nodee)
    r6 = Resistor(2., nodec, nodee)
    r7 = Resistor(2., noded, nodee)
    unknown_count = 7
    voltage = 5.
    web = ResistorWeb(
        [r1, r2, r3, r4, r5, r6, r7],
        {nodeb, nodec, noded}, nodea, nodee, voltage)
    solution = web.get_equations().solve()
    current = sum(
        [resistor.current for resistor in nodee.in_resistors],
        start=Equation([0] * unknown_count)).evaluate(solution)
    print('Test Case 3:')
    print('Total Voltage: ', voltage, 'V', sep='')
    print('Total Current: ', current, 'A', sep='')
    print('Equivalent Resistance: ', voltage / current, 'Ω', sep='')
    print()


if __name__ == '__main__':
    _test1()
    _test2()
    _test3()
