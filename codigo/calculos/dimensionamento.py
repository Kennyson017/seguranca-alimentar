import json, itertools
# ---------- Estrutura (linhas de centro, cm) ----------
W, D, H = 117.0, 57.0, 177.0      # entre eixos -> ~120x60x180 externo
ded = 1.3                          # deducao por ponta (encaixe ate o batente), cm
off = 7.0                          # eixo joelho -> eixo te no canto
zmid = 90.0                        # travessa traseira
cuts = []
def add(name, cc, n): cuts.append(dict(peca=name, cc=cc, corte=round(cc-2*ded,1), qtd=n))
add("Montante frontal", H, 2)
add("Montante traseiro inferior", zmid, 2)
add("Montante traseiro superior", H-zmid, 2)
add("Largura inferior (frente/fundo)", W-2*off, 2)
add("Largura superior (meia barra)", (W-2*off)/2, 4)
add("Travessa traseira a 90 cm", W, 1)
add("Profundidade (4 cantos)", D, 4)
add("Travessa central do LED", D, 1)
add("Niple joelho-te", off, 8)
pieces=[]
for c in cuts: pieces += [c['corte']]*c['qtd']
total=sum(pieces)
# first-fit decreasing in 600 cm bars with 0.3 cm kerf
bars=[]
for p in sorted(pieces, reverse=True):
    for b in bars:
        if sum(b)+len(b)*0.3+p<=600: b.append(p); break
    else: bars.append([p])
print("cortes", json.dumps(cuts, ensure_ascii=False, indent=0))
print("total tubo cm", round(total,1), "barras", len(bars), [round(sum(b),1) for b in bars])
for b in bars: print(b)
# ---------- Cobertura ----------
Wo,Do,Ho=1.20,0.60,1.80
area = 2*Wo*Ho + 2*Do*Ho + Wo*Do
print("area filme m2", round(area,2), "com 25% sobreposicao", round(area*1.25,2))
# ---------- Luz ----------
A = Wo*Do
PPF = 260   # umol/s placa 100 W (ficha Redfarm RQ100)
util = 0.75
ppfd = PPF*util/A
for h in (6,8,10,12):
    print("LED h",h,"PPFD",round(ppfd),"DLI add",round(ppfd*h*3600/1e6,1))
# ---------- Agua ----------
plants=4; peak=2.0; typ=1.2
print("agua L/dia pico",plants*peak,"tipico",plants*typ)
res=40*0.85
print("autonomia dias pico",round(res/(plants*peak),1),"tipico",round(res/(plants*typ),1))
Q=1.5 # L/min bomba RS-385 (1.5-2.0)
dose=0.25 # L por planta por pulso
t=plants*dose/Q*60
print("tempo bomba por pulso s",round(t))
# ---------- Termica ----------
rho,cp=1.2,1005
fan=50*1.699/1  # 50 CFM -> m3/h
for nf in (1,2):
    V=nf*fan/3600*0.6  # 60% da vazao livre (perda pela tela)
    for Qw in (100,300,500):
        print("fans",nf,"carga W",Qw,"dT K",round(Qw/(rho*cp*V),1))
print("volume m3", round(Wo*Do*Ho,2), "renov/h 2 fans", round(2*fan*0.6/(Wo*Do*Ho)))
# ---------- Eletrica ----------
loads = [
 # nome, V, A, horas/dia, barramento
 ("Placa LED 100 W (driver proprio, rede)", None, None, 8, "AC", 100),
 ("Bomba diafragma RS-385", 12, 0.7, 4*t/3600*3, "12V", None),  # 3 pulsos/dia
 ("2 ventoinhas 120 mm", 12, 2*0.20, 8, "12V", None),
 ("ESP32 DevKit (Wi-Fi)", 3.3, 0.16, 24, "5V", None),
 ("ESP32-CAM (pico 310 mA)", 5, 0.12, 24, "5V", None),
 ("4 bobinas de rele (quando ligadas)", 5, 0.07*3, 8, "5V", None),
 ("Sensores (4 solo, DHT22, BH1750, boia)", 3.3, 0.03, 24, "5V", None),
]
eta_buck=0.85
tot_kwh=0; rows=[]
for n,V,I,h,bus,P in loads:
    if P is None: P=V*I
    Pin = P/eta_buck if bus=="5V" else P
    e = Pin*h*30/1000
    tot_kwh+=e; rows.append((n,round(P,2),round(Pin,2),round(h,2),bus,round(e,2)))
for r in rows: print(r)
peak12 = 12*0.7 + 12*0.4 + (3.3*0.25 + 5*0.31 + 5*0.07*4 + 3.3*0.03)/eta_buck
print("pico barramento 12V W", round(peak12,1), "A", round(peak12/12,2))
tar=1.20
print("kWh/mes", round(tot_kwh,1), "R$/mes", round(tot_kwh*tar,2))
led14 = 100*14*30/1000
print("pior caso LED 14h kWh", led14, "total", round(tot_kwh-24+led14,1), "R$", round((tot_kwh-24+led14)*tar,2))
