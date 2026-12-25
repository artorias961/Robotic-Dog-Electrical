"""Behavioural sub-circuits, all numbers from TI data sheets unless marked ASSUMED."""
U4='''* ---- TPS26630 (U4), BEHAVIOURAL, not a TI model. SLVSE94G numbers:
*  UVLO 1.2/1.122 V, 11 us off delay. OVP 1.2/1.122 V, 8.5/11/14 us off delay. RON 31 mohm.
*  dVdT 2 uA x25. Limit 18/R(ILIM). Fast trip at 2x limit after 3.2 us (2.2-4.5), 1 us above 45 A.
*  Turn-on delay 150 us if PGTH is high, else 742 us + 49.5 us/nF. PGOOD 70 ohm, 1.3 ms rise, 2.1 us fall.
*  ASSUMED: 20 us off time after a fast trip, tcl = time for the linear limiter to take hold, body diode OUT->IN.
.subckt TPS26630 in out uv ov slew pgth pg shdn iol=5.825 uvr=1.2 uvf=1.122 ovr=1.2 ovf=1.122 tov=11u tft=3.2u ron=31m tcl=50u cl_en=1 ft_en=1 ton0=0
Vs in a 0
Buv 0 uvq I=1m*((V(uv)>(V(uvq)>0.5 ? {uvf} : {uvr}) ? 1 : 0)-V(uvq))
Cuv uvq 0 15.9n ic={ton0}
Bovd 0 ovd I=V(ov)>(V(ovq)>0.5 ? {ovf} : {ovr}) ? (V(ovd)<1.5 ? 1u/{tov} : 0) : -V(ovd)*1
Covd ovd 0 1u ic=0
Bovq 0 ovq I=1m*(u(V(ovd)-1)-V(ovq))
Covq ovq 0 0.1n ic=0
Ben en 0 V=u(V(uvq)-0.5)*u(0.5-V(ovq))*u(V(shdn)-0.8)*u(V(in)-4.2)*u(0.5-V(lat))
Ren en 0 1meg
Bond 0 ond I=V(en)>0.5 ? (V(ond)<1.2 ? (V(pgth)>1.122 ? 1u/150u : 1u/5.692m) : 0) : -V(ond)*1
Cond ond 0 1u ic={1.2*ton0}
Bg 0 gon I=1m*(u(V(ond)-1)*u(V(en)-0.5)*u(0.5-V(ftq))-V(gon))
Cg gon 0 0.3n ic={ton0}
Bsl 0 slew I=V(gon)>0.5 ? (V(slew)<4.17 ? 2u : 0) : (V(pgth)>1.122 ? 0 : -V(slew)/17)
Bdem dem 0 V=(min(V(in),25*V(slew))-V(out))/{ron}
Rdem dem 0 1meg
Bcl 0 cl I={cl_en}*(V(dem)>{iol} ? (V(cl)<1 ? 1u/{tcl} : 0) : -V(cl)*0.2)+(V(ftq)>0.5 ? (V(cl)<1 ? 1 : 0) : 0)
Ccl cl 0 1u ic=0
Blim lim 0 V={iol}+(1-min(1,max(0,V(cl))))*300
Rlim lim 0 1meg
Bch a out I=V(gon)*(V(in)>V(out) ? max(0,min(V(dem),V(lim))) : (V(in)-V(out))/{ron})
Dbd out a DBU4
.model DBU4 D(IS=1e-9 N=1.05 RS=6m)
Bft 0 ftd I={ft_en}*(V(ftq)>0.5 ? -V(ftd)*5 : (i(Vs)>45 ? 1u/1u : (i(Vs)>{2*iol} ? 1u/{tft} : -V(ftd)*1)))
Cft ftd 0 1u ic=0
Bfq 0 ftq I=1m*((V(hd)>1 ? 0 : (u(V(ftd)-1)+u(V(ftq)-0.5)>0.5 ? 1 : 0))-V(ftq))
Cfq ftq 0 0.1n ic=0
Bhd 0 hd I=V(ftq)>0.5 ? 1u/20u : -V(hd)*1
Chd hd 0 1u ic=0
Bto 0 lt I=V(cl)>0.99 ? 1u/162m : -V(lt)*0.01
Cto lt 0 1u ic=0
Blat 0 lat I=1m*((V(shdn)<0.8 ? 0 : (u(V(lt)-1)+u(V(lat)-0.5)>0.5 ? 1 : 0))-V(lat))
Clat lat 0 1n ic=0
Bpgo 0 pgo I=V(gon)*u(V(pgth)-(V(pgo)>0.9 ? 1.122 : 1.2))>0.5 ? (V(pgo)<1 ? 1u/1.3m : 0) : -V(pgo)*0.5
Cpgo pgo 0 1u ic={ton0}
Bpg pg 0 I=V(in)>4.2 ? (V(pgo)>0.98 ? V(pg)*1e-9 : V(pg)/70) : V(pg)*1e-9
.ends
'''
U5='''* ---- TPS259474L (U5-U7, U10, U11, U16), BEHAVIOURAL, not a TI model. SLVSFC9C numbers:
*  EN and OVLO 1.2/1.09 V, OVLO acts in 1.2 us, circuit breaker latches in 2 us above 1.2x limit with ITIMER open,
*  fast trip 0.5 us above 2.01x limit, ramp = 2 uA / C(dVdt), 28 mohm, blocks reverse current. PG 12 us.
.subckt TPS259474L in out en ov pgth pg dv ilim=3.498 ron=28.2m ton0=0 v0=0
Vs in a 0
Beq 0 eq I=1m*((V(en)>(V(eq)>0.5 ? 1.09 : 1.2) ? 1 : 0)-V(eq))
Ceq eq 0 5n ic={ton0}
Boq 0 oq I=1m*((V(ov)>(V(oq)>0.5 ? 1.09 : 1.2) ? 1 : 0)-V(oq))
Coq oq 0 1.73n ic=0
Bg 0 gon I=1m*(u(V(eq)-0.5)*u(0.5-V(oq))*u(0.5-V(lat))*u(V(in)-2.5)-V(gon))
Cg gon 0 0.1n ic={ton0}
Cin dv 0 71p ic={v0+5*ton0}
Bdv 0 dv I=V(gon)>0.5 ? (V(dv)<V(in)+5 ? 2u : 0) : -V(dv)/50
Bdem dem 0 V=(min(V(in),V(dv))-V(out))/{ron}
Rdem dem 0 1meg
Bst st 0 V=V(in)-V(out)>0.6 ? 1 : 0
Rst st 0 1meg
Bch a out I=V(gon)*max(0,V(up)>0.5 ? V(dem) : min(V(dem),{ilim}))
Bup 0 up I=1m*(V(gon)*(V(up)>0.5 ? 1 : u(0.15-V(in)+V(out)))-V(up))
Cup up 0 10n ic={ton0}
Bcb 0 cb I=V(up)>0.5 ? (i(Vs)>{2.01*ilim} ? 1u/0.5u : (i(Vs)>{1.2*ilim} ? 1u/2u : (i(Vs)>{ilim} ? 1u/20u : -V(cb)*1))) : -V(cb)*1
Ccb cb 0 1u ic=0
Blat 0 lat I=1m*((V(en)<0.5 ? 0 : (u(V(cb)-1)+u(V(lat)-0.5)>0.5 ? 1 : 0))-V(lat))
Clat lat 0 0.1n ic=0
Bpgo 0 pgo I=1m*(V(up)*u(V(pgth)-(V(pgo)>0.5 ? 1.09 : 1.2))-V(pgo))
Cpgo pgo 0 17n ic={ton0}
Bpg pg 0 I=V(pgo)>0.5 ? V(pg)*1e-7 : V(pg)/50
.ends
'''
U12='''* ---- TPS259830L (U12, U15, U17), BEHAVIOURAL, not a TI model. SLVSHH5C numbers:
*  EN 1.2/1.1 V. Limit 1460/R+0.11 A regulated after about 588 us, fast trip 86.4 A (PG high) or 2x limit (start or limiting) in 0.4 us,
*  ramp 4600 pF V/ms / C(dVdt), 2.7 mohm. No reverse blocking: body diode OUT->IN. Thermal shutdown is NOT modelled.
.subckt TPS259830L in out en dv ilim=5.97 ron=2.7m ton0=0 v0=0 tlim=588u
Vs in a 0
Beq 0 eq I=1m*((V(en)>(V(eq)>0.5 ? 1.1 : 1.2) ? 1 : 0)-V(eq))
Ceq eq 0 10n ic={ton0}
Bg 0 gon I=1m*(u(V(eq)-0.5)*u(0.5-V(ftq))*u(V(in)-2.45)-V(gon))
Cg gon 0 0.15n ic={ton0}
Bdv 0 dv I=V(gon)>0.5 ? (V(dv)<V(in)+5 ? 4.6u : 0) : -V(dv)/50
Cdi dv 0 0.9n ic={v0+5*ton0}
Bdem dem 0 V=(min(V(in),V(dv))-V(out))/{ron}
Rdem dem 0 1meg
Bup 0 up I=1m*(V(gon)*(V(up)>0.5 ? u(0.33-V(in)+V(out)) : u(0.05-V(in)+V(out))*u(V(dv)-V(in)-3))-V(up))
Cup up 0 173n ic={ton0}
Bcl 0 cl I=V(up)>0.5 ? (V(dem)>{ilim} ? (V(cl)<1 ? 1u/{tlim} : 0) : -V(cl)*0.1) : (V(cl)<1 ? 1 : 0)
Ccl cl 0 1u ic={1-ton0}
Blim lim 0 V=(V(cl)>0.98 ? (V(out)<0.91 ? {0.5*ilim} : {ilim}) : 500)
Rlim lim 0 1meg
Bch a out I=V(gon)*(V(in)>V(out) ? max(0,min(V(dem),V(lim))) : (V(in)-V(out))/{ron})
Dbd out a DBU12
.model DBU12 D(IS=1e-10 N=1.05 RS=3m)
Bft 0 ftd I=V(ftq)>0.5 ? -V(ftd)*5 : (i(Vs)>(V(up)>0.5 ? 86.4 : {2*ilim}) ? 1u/0.4u : -V(ftd)*1)
Cft ftd 0 1u ic=0
Bfq 0 ftq I=1m*((V(hd)>1 ? 0 : (u(V(ftd)-1)+u(V(ftq)-0.5)>0.5 ? 1 : 0))-V(ftq))
Cfq ftq 0 0.05n ic=0
Bhd 0 hd I=V(ftq)>0.5 ? 1u/50u : -V(hd)*1
Chd hd 0 1u ic=0
.ends
'''
Q1='''* ---- SUM110P06-07L (Q1): level-1 PMOS fitted to 5.5 mohm at -10 V, Vth -2 V (data sheet -1 to -3),
*  Cgs 10.5 nF, gate-drain charge fitted to Crss 0.9-1.1 nF at 25 V and Qgd about 50-60 nC at 30 V, Coss 1.2 nF. Body diode BV set to 62 V (rating -60 V).
.model QP PMOS(LEVEL=1 VTO={vtq} KP=60 LAMBDA=0.01 RD=1.7m RS=1.7m CGSO=0 CGDO=0)
.model DQ1 D(IS=1e-10 N=1.1 RS=3m BV=62 IBV=1m CJO=1.8n VJ=0.7 M=0.4 TT=60n)
.subckt SUM110P06 g d s
M1 d g1 s s QP W=1 L=1
Rg g g1 3
Cgs g1 s 10.5n
Cgd g1 d q='V(g1,d)>0 ? 9.1n*(sqrt(1+V(g1,d)/0.7)-1) : 6.5n*V(g1,d)'
Dbody d s DQ1
.ends
'''
def TVS(name,sub,vbr,vc,ipp,bi=False):
    rz='%.4f'%((vc-(31.9 if bi else vbr[1]))/ipp)   # number, not an expression: ngspice pastes {a/b} into B sources without brackets
    if bi:return f'''* ---- {name}: bidirectional, VBR {{vbr}} and straight line to {vc} V at {ipp} A (10/1000 data sheet point)
.subckt {sub} a k vbr={vbr}
B1 a k I=(V(a,k)>{{vbr}} ? (V(a,k)-{{vbr}})/{rz} : (V(a,k)<-{{vbr}} ? (V(a,k)+{{vbr}})/{rz} : 0))+V(a,k)*1e-7
C1 a k 1.5n
.ends
'''
    return f'''* ---- {name}: unidirectional, pin k = cathode, VBR {{vbr}} and line to {vc} V at {ipp} A
.subckt {sub} k a vbr={vbr[0]}
B1 k a I=(V(k,a)>{{vbr}} ? (V(k,a)-{{vbr}})/{rz} : 0)+V(k,a)*1e-7
D1 a k DF
.model DF D(IS=1e-9 N=1 RS=10m)
C1 k a 1n
.ends
'''
D1=TVS('SMCJ26CA (D1)','SMCJ26CA',30.4,42.1,35.6,True)
SS54='''* ---- SS54 Schottky: 0.55 V at 5 A
.model SS54 D(IS=3e-6 N=1.05 RS=25m BV=45 CJO=500p)
'''
Z12='''* ---- BZT52C12 zener 12 V
.model Z12 D(IS=1e-12 N=1 RS=5 BV=11.8 IBV=5m CJO=80p)
'''
Q5='''* ---- AOD4184A (Q5): level-1 NMOS, Vth 2.1 V (1.7-2.6), 5.8 mohm, Ciss 1.5 nF, Crss 0.135 nF, BVDSS 40 V
.model QN NMOS(LEVEL=1 VTO=2.1 KP=40 LAMBDA=0.01 RD=2.5m RS=0.5m)
.model DQ5 D(IS=1e-10 N=1.05 RS=5m BV=42 CJO=400p TT=26n)
.subckt AOD4184 g d s
M1 d g1 s s QN W=1 L=1
Rg g g1 3.5
Cgs g1 s 1.36n
Cgd g1 d 0.135n
Dbody s d DQ5
.ends
'''
