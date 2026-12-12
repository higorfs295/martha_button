import schemdraw
import schemdraw.elements as elm
schemdraw.use('matplotlib')
with schemdraw.Drawing(file='fase2.png', dpi=170, show=False) as d:
    d.config(unit=2.2, fontsize=13, lw=1.3)
    y0 = 0
    d += elm.Label().at((0, y0)).label('+15,5 V\n(após F2)', loc='left', halign='right')
    d += elm.Line().at((0, y0)).to((5.0, y0))
    d += (vin := elm.Dot().at((1.9, y0)).label('VIN', loc='top'))
    d += (q := elm.PFet(theta=90).reverse().anchor('source').at((5.0, y0)))
    d += elm.Label().at(((q.source[0] + q.drain[0]) / 2, y0 + 0.75)).label('Q2  IPB180P04P4L-02 (P-MOS)')
    xd = q.drain[0]
    d += elm.Line().at(q.drain).to((xd + 4.2, y0))
    xo = xd + 4.2
    d += (vo := elm.Dot().at((xo, y0)).label('VOUT', loc='top'))
    d += elm.Resistor().at((xo, y0)).right().label('Rsh 2 mΩ\n(INA226)', loc='bottom')
    d += (o2 := elm.Dot())
    d += elm.Line().right(3.6)
    d += elm.Label().label('JA12 → 20× MX-28', loc='right', halign='left')
    # retorno saída→entrada
    d += elm.Line().at((xo, y0)).up(1.6)
    d += elm.Schottky().left().to((1.9, y0 + 1.6)).label('D9 Schottky (retorno saída → entrada)', loc='top')
    d += elm.Line().down(1.6)
    # roda livre e TVS
    xr = o2.center[0] + 1.4
    d += elm.Line().at(o2.center).to((xr, y0))
    d += elm.Line().at((xr, y0)).down(0.9)
    d += (j := elm.Dot())
    d += elm.Schottky().down(2.0).reverse().label('D10\nroda\nlivre', loc='bottom', ofst=0.15)
    d += elm.Ground()
    d += elm.Line().at(j.center).right(2.2)
    d += elm.DiodeTVS().down(2.0).reverse().label('D11\nTVS\n~20 V', loc='bottom', ofst=0.15)
    d += elm.Ground()
    # rede do gate
    gx = q.gate[0]
    yG = -2.6
    d += elm.Line().at(q.gate).to((gx, yG))
    d += (G := elm.Dot().label('G', loc='right'))
    d += elm.Resistor().at((3.4, y0)).down().to((3.4, yG)).label('R1 22 kΩ', loc='bottom')
    d += elm.Line().at((3.4, yG)).to((gx, yG))
    d += elm.Capacitor().at((1.9, y0)).down().to((1.9, yG)).label('C1\n100 nF', loc='top')
    d += elm.Line().at((1.9, yG)).to((3.4, yG))
    d += elm.Dot().at((3.4, y0)); d += elm.Dot().at((3.4, yG))
    # soft-start: VOUT -> C2 -> X -> D12 -> R3 -> G ; R4 de X para VIN
    yX = -4.6
    d += elm.Capacitor().at((xo, y0)).down().to((xo, yX)).label('C2 330 nF', loc='bottom')
    d += (X := elm.Dot().at((xo, yX)).label('X', loc='right'))
    d += elm.Diode().at((xo, yX)).left().label('D12', loc='top')
    d += elm.Resistor().left().to((gx, yX)).label('R3 1 kΩ', loc='bottom')
    d += elm.Line().at((gx, yX)).to((gx, yG))
    d += elm.Dot().at((gx, yX))
    d += elm.Line().at((xo, yX)).down(0.9)
    d += elm.Resistor().right(2.6).label('R4 100 kΩ', loc='bottom')
    d += elm.Vdd().label('VIN')
    # acionamento
    d += elm.Resistor().at((gx, yX)).down(2.2).label('R2 22 kΩ', loc='bottom')
    d += (q3 := elm.NFet().theta(0).reverse().anchor('drain').label('Q3\n2N7002 /\nBSS138', loc='right', ofst=0.1))
    d += elm.Ground().at(q3.source)
    gq = q3.gate
    d += elm.Line().at(gq).to((gq[0] - 1.6, gq[1]))
    d += (ic := elm.Ic(pins=[elm.IcPin(name='', anchorname='OUT', side='right'),
                             elm.IcPin(name='', anchorname='IN', side='left')],
                       size=(3.4, 1.5)).theta(0).anchor('OUT').at((gq[0] - 1.6, gq[1])).label('Temporizador\nCat. 0 / Cat. 1\n(J2 seleciona)'))
    d += elm.Line().at(ic.IN).left(0.8)
    d += elm.Label().label('do nó L\n(selo, fase 1)', loc='left', halign='right')
