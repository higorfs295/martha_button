import schemdraw
import schemdraw.elements as elm
schemdraw.use('matplotlib')
with schemdraw.Drawing(file='fase1.png', dpi=170, show=False) as d:
    d.config(unit=2.2, fontsize=13, lw=1.3)
    # ---------- potência ----------
    d += elm.Label().at((0.2, 0)).label('+BAT\n16,8 V', loc='left', halign='right')
    d += elm.Line().right(0.5).at((0.4, 0))
    d += elm.Fuse().right().label('F1 15 A')
    d += (sd := elm.Ic(pins=[elm.IcPin(name='', anchorname='IN', side='left'),
                             elm.IcPin(name='', anchorname='OUT', side='right')],
                       size=(2.9, 1.5)).theta(0).anchor('IN').label('Step-down\n15,5 V (300 W)'))
    d += elm.Line().right(1.0).at(sd.OUT)
    d += (P := elm.Dot().label('P', loc='top'))
    d += elm.Fuse().right().label('F2 10 A')
    d += elm.Line().right(0.6)
    d += elm.Switch().right().label('K2 contato NA\nMetaltex SB 40 A', loc='top')
    d += elm.Line().right(0.6)
    d += (Q := elm.Dot().label('Q', loc='top'))
    d += elm.Line().right(3.6)
    d += elm.Label().label('JA12 → 20× MX-28', loc='right', halign='left')
    d += elm.Line().down(1.2).at(Q.center)
    d += (q2 := elm.Dot())
    d += elm.Schottky().down(1.8).reverse().label('D3\nSchottky\nroda livre', loc='bottom', ofst=0.15)
    d += elm.Ground()
    d += elm.Line().right(2.6).at(q2.center)
    d += elm.DiodeTVS().down(1.8).reverse().label('D4\nTVS ~20 V', loc='bottom', ofst=0.15)
    d += elm.Ground()
    # ---------- comando ----------
    px = P.center[0]
    d += elm.Line().at((px, 0)).down(1.0)
    d += elm.Fuse().down(1.6).label('F3 0,5 A', loc='bottom')
    d += elm.Line().down(0.4)
    ax = px - 5.0
    yc = -3.0
    d += elm.Line().at((px, yc)).to((ax, yc))
    d += elm.Button(nc=True).at((ax, yc)).down(2.0).label('S1 cogumelo no robô\n(NF, abertura direta)', loc='bottom', ofst=0.2)
    d += elm.Button(nc=True).down(2.0).label('S2 cogumelo pendente\n(NF, no cabo)', loc='bottom', ofst=0.2)
    yA = yc - 4.0
    d += elm.Dot().at((ax, yA)).label('A', loc='left')
    xl = ax + 3.6
    d += elm.Line().at((ax, yA)).to((xl, yA))
    yK = yA - 2.2
    d += elm.Button().at((ax, yA)).down(2.2).label('RESET\n(NA)', loc='top', ofst=0.2)
    d += elm.Dot().at((ax, yK)).label('K', loc='left')
    d += elm.Switch().at((xl, yA)).down(2.2).label('K1 (NA)\nselo', loc='bottom', ofst=0.2)
    d += elm.Dot().at((xl, yK)).label('L', loc='right')
    d += elm.Diode().at((xl, yK)).left().to((ax, yK)).label('D5', loc='bottom')
    # ramo K1: K -> Rs1 -> bobina K1 -> M1 -> Q1
    yt = yK - 0.6
    d += elm.Line().at((ax, yK)).to((ax, yt))
    d += elm.Dot().at((ax, yt))
    d += elm.Resistor().at((ax, yt)).down(2.0).label('Rs1 120 Ω', loc='bottom')
    d += elm.Inductor2(loops=2).down(2.0).label('K1 bobina 12 V\n(SRD-12VDC)', loc='bottom')
    yM = yt - 4.0
    d += elm.Dot().at((ax, yM)).label('M1', loc='right')
    d += elm.Line().at((ax, yt)).left(1.8)
    d += elm.Zener().down(2.0).label('Z1\n15 V', loc='top', ofst=0.1)
    d += elm.Diode().down(2.0).reverse().label('D7', loc='top', ofst=0.1)
    d += elm.Line().to((ax, yM))
    d += (q1 := elm.NFet().at((ax, yM)).theta(0).reverse().anchor('drain').label('Q1 BSS138', loc='right', ofst=0.1))
    d += elm.Ground().at(q1.source)
    d += elm.Line().at((ax, yM)).right(3.2)
    d += elm.Switch().down().to((ax + 3.2, q1.source[1])).label('J1', loc='bottom')
    d += elm.Line().to(q1.source)
    d += elm.Line().at(q1.gate).left(0.6)
    d += elm.Label().label('K1_EN\n(Teensy, pino [A DEFINIR])\npull-down 100 kΩ', loc='left', halign='right')
    # ramo K2: L -> Rs2 -> bobina K2 -> GND
    x2 = xl + 3.0
    d += elm.Line().at((xl, yK)).to((xl, yt))
    d += elm.Dot().at((xl, yt))
    d += elm.Line().at((xl, yt)).to((x2, yt))
    d += elm.Dot().at((x2, yt))
    d += elm.Resistor().at((x2, yt)).down(2.0).label('Rs2\n27 Ω 1 W', loc='top')
    d += elm.Inductor2(loops=2).down(2.0).label('K2 bobina\n12 V (SB,\n141 Ω)', loc='top')
    d += elm.Dot().at((x2, yM))
    d += elm.Ground().at((x2, yM))
    d += elm.Line().at((x2, yt)).right(2.0)
    d += elm.Zener().down(2.0).label('Z2\n15 V', loc='bottom', ofst=0.1)
    d += elm.Diode().down(2.0).reverse().label('D8', loc='bottom', ofst=0.1)
    d += elm.Line().to((x2, yM))
    # opto -> Teensy
    x3 = x2 + 5.6
    d += elm.Line().at((x2 + 2.0, yt)).to((x3, yt))
    d += elm.Dot().at((x2 + 2.0, yt))
    d += elm.Resistor().at((x3, yt)).down(2.0).label('4,7 kΩ', loc='bottom')
    d += elm.Dot()
    yl = yt - 2.0
    d += elm.LED().down(2.0).label('LED do\nopto PC817', loc='top')
    d += elm.Ground()
    d += elm.Line().at((x3, yl)).right(1.6)
    d += elm.Diode().down(2.0).reverse().label('D13\n1N4148', loc='bottom')
    d += elm.Line().left(1.6)
    d += elm.Label().at((x3 + 0.4, yl - 3.2)).label('saída do opto → Teensy (pull-up 3,3 V)', halign='left')
