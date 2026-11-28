# T00 · Calcolo scientifico: integrazione numerica di profili misurati e ordine di convergenza.
CODE = r"""# Profilo di {{yname}} lungo {{xname}}: 201 misure equispaziate.
x <- observations${{x}}
y <- {{yexpr}}
stopifnot(length(x) == 201, all(abs(diff(diff(x))) < 1e-6 * diff(range(x))))

# Tre regole di integrazione sulle misure conservate, a coppie di intervalli di ampiezza h:
# punto medio (rettangolo largo 2h sul punto centrale), trapezi e Simpson, che le combina.
integra <- function(x, y, metodo) {
  n <- length(x) - 1
  stopifnot(n %% 2 == 0)
  h <- diff(x)
  i <- seq(1, n, by = 2)
  switch(metodo,
    medio = sum(2 * h[i] * y[i + 1]),
    trapezi = sum(h * (y[-1] + y[-length(y)]) / 2),
    simpson = sum(h[i] / 3 * (y[i] + 4 * y[i + 1] + y[i + 2])))
}
passo <- as.integer(p$passo)
idx <- seq(1, length(x), by = passo)
stima <- integra(x[idx], y[idx], p$metodo) * {{fattore}}
riferimento <- integra(x, y, "simpson") * {{fattore}}

# Errore relativo per tutti i passi e i tre metodi. L'ordine di convergenza è la pendenza della retta
# fra log(errore) e log(passo) per il metodo scelto, stimata sui passi da quello scelto in su.
passi <- c(1, 2, 4, 5, 10, 20, 25, 50)
err <- expand.grid(passo = passi, metodo = c("medio", "trapezi", "simpson"), stringsAsFactors = FALSE)
err$errore <- mapply(function(k, m) {
  j <- seq(1, length(x), by = k)
  abs(integra(x[j], y[j], m) * {{fattore}} - riferimento) / abs(riferimento) * 100
}, err$passo, err$metodo)
e1 <- err$errore[err$passo == passo & err$metodo == p$metodo]
scelti <- err[err$metodo == p$metodo & err$passo >= passo & err$errore > 0, ]
ordine <- if (nrow(scelti) >= 3) unname(coef(lm(log10(errore) ~ log10(passo), data = scelti))[2]) else NA_real_
metrics <- metric(
  "Punti usati" = length(idx),
  "{{passonome}}" = f(passo * diff(x[1:2]), 3),
  "{{stimanome}}" = f(stima, 4),
  "Riferimento con tutti i punti" = f(riferimento, 4),
  "Errore relativo [%]" = f(e1, 2),
  "Ordine di convergenza stimato" = f(ordine, 2)
)
data <- data.frame(x = x[idx], y = y[idx])
names(data) <- c("{{x}}", "{{ycol}}")

# Profilo completo con i punti usati e la loro interpolazione; errore relativo contro il passo.
tutti <- data.frame(x = x, y = y)
g1 <- ggplot(tutti, aes(x = x, y = y)) +
  geom_area(data = data.frame(x = x[idx], y = y[idx]), fill = col_geo[1], alpha = 0.18) +
  geom_line(colour = "grey55") +
  geom_point(data = data.frame(x = x[idx], y = y[idx]), colour = col_geo[2], size = 2) +
  labs(title = "{{titolo1}}", subtitle = paste(length(idx), "punti usati, metodo:", p$metodo),
       x = "{{xlab}}", y = "{{ylab}}"){{g1extra}}
err$h <- err$passo * diff(x[1:2])
g2 <- ggplot(err[err$errore > 0, ], aes(x = h, y = errore, colour = metodo)) +
  geom_line(linewidth = 1) + geom_point(size = 2) +
  geom_point(data = data.frame(h = passo * diff(x[1:2]), errore = e1)[e1 > 0, ], aes(x = h, y = errore),
             inherit.aes = FALSE, shape = 21, size = 5, colour = "black") +
  scale_x_log10() + scale_y_log10() + scale_colour_manual(values = col_geo[1:3]) +
  labs(title = "Errore relativo e passo di campionamento",
       subtitle = "Riferimento: Simpson con tutte le misure; cerchio: scelta corrente",
       x = "{{passolab}}", y = "Errore relativo [%]")
plots <- list(g1, g2)
"""

PASSI = [('1', 'Ogni misura (201 punti)'), ('2', 'Una misura su 2 (101 punti)'), ('4', 'Una misura su 4 (51 punti)'),
         ('5', 'Una misura su 5 (41 punti)'), ('10', 'Una misura su 10 (21 punti)'), ('20', 'Una misura su 20 (11 punti)'),
         ('25', 'Una misura su 25 (9 punti)'), ('50', 'Una misura su 50 (5 punti)')]

MODULE = dict(
    id='T00',
    prerequisites=['T00', 'M01'],
    preparation='Area sotto una curva, unità di misura e loro conversione, logaritmi per leggere un grafico errore-passo.',
    formula=r'\begin{gathered}T_h=\sum_i \tfrac{h}{2}\,(y_i+y_{i+1}),\qquad M_{2h}=\sum_j 2h\,y_{2j+1}\\ S_h=\tfrac13\,\bigl(T_{2h}+2M_{2h}\bigr)\end{gathered}',
    formulaExplanation='h è la distanza fra due misure conservate. I trapezi uniscono le misure con segmenti; il punto medio usa, per ogni coppia di intervalli, il rettangolo costruito sulla misura centrale; Simpson combina le due regole sulla stessa coppia di intervalli e coincide con l’integrale della parabola per tre punti. Per una funzione liscia l’errore dei trapezi e del punto medio decresce come h², quello di Simpson come h⁴.',
    controls=[
        dict(key='metodo', type='select', label='Regola di integrazione', value='trapezi',
             options=[dict(value='trapezi', label='Trapezi'), dict(value='medio', label='Punto medio su due intervalli'), dict(value='simpson', label='Simpson')]),
        dict(key='passo', type='select', label='Misure conservate', value='5', options=[dict(value=v, label=l) for v, l in PASSI]),
    ],
    code=CODE,
    limitations=[
        'Il riferimento è calcolato dalle stesse misure: l’errore relativo descrive l’effetto della regola e del passo, mentre l’errore di misura resta incluso anche nel riferimento.',
    ],
    sources=[
        dict(label='Sommariva · Integrazione numerica, Università di Padova', url='https://www.math.unipd.it/~alvise/CN/TEORIA/INTEGRAZIONE_TEORIA/integrazione.pdf'),
        dict(label='Wikipedia · Simpson’s rule', url='https://en.wikipedia.org/wiki/Simpson%27s_rule'),
    ],
    reading='Con la regola [[p.metodo]] e una misura conservata ogni [[p.passo]] ([[Punti usati]] punti, passo di [[{{passonome}}]] {{xunit}}) l’integrale vale [[{{stimanome}}]] {{iunit}}, contro [[Riferimento con tutti i punti]] {{iunit}} con tutte le misure: errore relativo del [[Errore relativo [%]]]%. L’ordine di convergenza stimato dai passi più grossolani vale [[Ordine di convergenza stimato]].',
    variants=[dict(metodo='simpson'), dict(metodo='medio'), dict(passo='25'), dict(passo='10'), dict(passo='1', metodo='trapezi')],
    guide=dict(
        introduction='Un integrale calcolato da misure discrete dipende dalla regola di quadratura e dalla distanza fra le misure. La soluzione integra il profilo con tre regole, confronta ciascuna stima con il riferimento ottenuto da tutte le misure e osserva come l’errore decresce quando il passo si riduce, collegando la velocità di convergenza alla regolarità del profilo.',
        hints=[
            'Che cosa rappresenta geometricamente la somma dei trapezi? E il rettangolo costruito sulla misura centrale di due intervalli?',
            'Se il passo si dimezza e l’errore si riduce di quattro volte, quale pendenza ha la retta nel grafico logaritmico dell’errore?',
            'Dove il profilo cambia rapidamente, quante misure conservate cadono nel tratto in cui il cambiamento avviene?',
        ],
        stages=[
            dict(title='Leggere il profilo', blocks=[0],
                 explanation='Il codice estrae la coordinata {{xdel}} e calcola la grandezza da integrare, {{yname}}. Il controllo verifica che le misure siano 201 ed equispaziate, condizione richiesta dalle regole composte usate nel seguito.',
                 observe='Le misure sono 201, separate da {{dx}}.'),
            dict(title='Integrare con tre regole', blocks=[1],
                 explanation='La funzione integra applica la regola scelta alle misure conservate, una ogni passo. Il punto medio e Simpson lavorano su coppie di intervalli e richiedono un numero pari di intervalli, garantito dalle scelte disponibili. Il riferimento usa tutte le 201 misure con Simpson; il fattore {{fattore}} converte il risultato in {{iunit}}.',
                 observe='Con una misura su 5 e i trapezi la stima vale [[v0|{{stimanome}}]] {{iunit}}, contro [[v0|Riferimento con tutti i punti]] {{iunit}} del riferimento.'),
            dict(title='Misurare la convergenza', blocks=[2],
                 explanation='Per ogni passo e ogni regola il codice calcola l’errore relativo rispetto al riferimento. La pendenza della retta fra log(errore) e log(passo), stimata sui passi dal valore scelto in su, misura l’ordine di convergenza: 2 per trapezi e punto medio, 4 per Simpson quando il profilo è liscio.',
                 observe='Con una misura su 5 l’errore relativo dei trapezi vale [[v0|Errore relativo [%]]]% e la pendenza stimata dai passi più grossolani vale [[v0|Ordine di convergenza stimato]].'),
            dict(title='Rappresentare profilo ed errore', blocks=[3],
                 explanation='Il primo grafico mostra il profilo completo in grigio, le misure conservate e l’area sotto la spezzata che le unisce. Il secondo riporta in scala logaritmica l’errore relativo delle tre regole contro il passo, con un cerchio sulla scelta corrente.',
                 observe=''),
        ],
        interpretation=[],
        alternatives=[
            'L’estrapolazione di Richardson combina le stime dei trapezi con passo h e 2h, (4T_h − T_2h)/3, e coincide con Simpson: è il modo più semplice per migliorare una regola quando il profilo è liscio.',
            'Una quadratura adattiva infittisce le misure dove il profilo cambia rapidamente; per dati già raccolti, il suo analogo è un campionamento futuro più fitto nei tratti critici.',
        ],
        pitfalls=[
            'Il riferimento costruito dalle stesse misure controlla l’effetto del passo e della regola, e lascia fuori l’errore di misura.',
            'Una pendenza stimata su pochi passi, o su errori vicini al rumore di misura, fornisce un ordine di convergenza instabile.',
            'Con tutte le misure Simpson coincide con il riferimento per costruzione: l’errore nullo non indica una misura perfetta.',
        ],
    ),
)

WORLDS = {
    'T00-b': dict(
        planet='Aster b', family='gaia', seed=10,
        title='La portata di un fiume di Aster b da una sezione misurata',
        question='Quante verticali di misura servono per calcolare la portata del fiume con un errore inferiore all’1%?',
        narrative=[
            'La portata di un fiume è il volume d’acqua che attraversa una sezione in un secondo. Gli idrometristi la misurano dividendo la sezione in strisce verticali: in ciascuna rilevano profondità e velocità media e poi sommano i prodotti. Lo U.S. Geological Survey indica che un alveo naturale va diviso in almeno 25 sottosezioni per descriverne la geometria irregolare.',
            'Sulla sezione larga 40 m di un fiume di Aster b profondità e velocità media sono state misurate ogni 0,2 m, per 201 verticali. Il prodotto della profondità per la velocità è la portata per unità di larghezza, in m²/s; il suo integrale lungo la sezione è la portata in m³/s.',
            'L’indagine sottocampiona le verticali e confronta tre regole di integrazione con il valore ottenuto da tutte le misure, per capire quanto si perde lavorando con un numero realistico di verticali.',
        ],
        steps=[
            'Leggi la portata stimata con una verticale ogni metro e con tutte le verticali.',
            'Riduci le verticali a 9 e a 5 e confronta l’errore delle tre regole.',
            'Osserva nel grafico dell’errore quale regola converge più rapidamente.',
        ],
        limitations=['Sezione sintetica liscia, con profondità e velocità misurate con un errore relativo dello 0,05%; negli alvei reali massi e barre rendono il profilo irregolare.'],
        sources=[
            dict(label='USGS · Mid-section measurements', url='https://www.usgs.gov/hydroacoustics/mid-section-measurements'),
            dict(label='Turnipseed e Sauer 2010 · Discharge measurements at gaging stations, USGS TM 3-A8', url='https://pubs.usgs.gov/publication/tm3A8'),
        ],
        names=dict(x='distanza_m', yexpr='observations$profondita_m * observations$velocita_ms', fattore='1', iunit='m³/s', xunit='m',
                   dx='0,2 m', passonome='Distanza fra le verticali [m]', stimanome='Portata stimata [m³/s]', ycol='portata_unitaria_m2s',
                   titolo1='Portata per unità di larghezza lungo la sezione', xlab='Distanza dalla sponda sinistra [m]',
                   ylab='Profondità per velocità [m²/s]', passolab='Distanza fra le verticali [m]', g1extra='',
                   xname='la distanza dalla sponda', xdel='della distanza dalla sponda', yname='la portata per unità di larghezza'),
        observe={'3': 'Gli errori restano piccoli finché le verticali descrivono la forma della sezione: con una verticale ogni 2 m l’errore dei trapezi vale [[v4|Errore relativo [%]]]%, con una ogni 5 m sale a [[v3|Errore relativo [%]]]%. Le tre curve dell’errore hanno pendenze simili, fra 2,7 e 2,9.'},
        interpretation=['Con 41 verticali, una ogni metro, la portata calcolata con i trapezi è [[v0|Portata stimata [m³/s]]] m³/s, a [[v0|Errore relativo [%]]]% dal valore ottenuto con tutte le misure. Una sezione regolare come questa è descritta bene anche con meno delle 25 sottosezioni raccomandate per gli alvei naturali: con 21 verticali l’errore resta [[v4|Errore relativo [%]]]%, e con 9 verticali raggiunge [[v3|Errore relativo [%]]]%.', 'Le tre regole convergono con pendenze vicine e Simpson non guadagna sulle altre. Vicino alle sponde la velocità cresce con la profondità elevata a 2/3, per cui la portata per unità di larghezza cresce come la distanza dalla sponda elevata a 5/3: la sua derivata seconda diverge sulla sponda, e questa irregolarità, invisibile nel grafico, limita l’ordine di tutte le regole.'],
        gen=dict(forma='sezione', x0=0, x1=40, hmax=2.4, vmax=1.15, rumore=0.0005),
        columns=dict(distanza_m='distanza dalla sponda sinistra, m', profondita_m='profondità della verticale, m', velocita_ms='velocità media sulla verticale, m/s'),
        dataset='Sezione sintetica di un fiume con 201 verticali di profondità e velocità',
        processing=['Profondità 2,4 · 4u(1 − u)(1 + 0,18 sin 2πu) m, con u frazione della larghezza di 40 m.', 'Velocità media 1,15 (d/d_max)^(2/3) m/s.', 'Errore di misura relativo gaussiano con deviazione standard 0,05%.'],
        limits=['Sezione liscia e simmetrica nelle sponde; nessuna variazione del livello durante la misura.'],
    ),
    'T00-c': dict(
        planet='Aster c', family='temperate', seed=11,
        title='L’energia solare di una giornata ad Aster c',
        question='Con quale intervallo di registrazione l’irradianza di una giornata con nubi sparse fornisce l’energia ricevuta con un errore inferiore all’1%?',
        narrative=[
            'Un piranometro misura l’irradianza solare globale, cioè la potenza ricevuta da una superficie orizzontale, in W/m². L’energia di una giornata, usata in agronomia, in climatologia e nella progettazione degli impianti fotovoltaici, è l’integrale dell’irradianza nel tempo.',
            'La stazione meteorologica di Aster c ha registrato una giornata dalle 4 alle 20, con 201 misure a intervalli di 4,8 minuti. Tre nubi passano davanti al Sole verso le 11.12, le 13.36 e le 15.06 e riducono l’irradianza per pochi minuti.',
            'Moltiplicando W/m² per ore si ottengono wattora per metro quadrato; il fattore 0,0036 li converte in megajoule per metro quadrato. L’indagine valuta come la breve durata delle nubi limiti l’intervallo di registrazione accettabile.',
        ],
        steps=[
            'Calcola l’energia con tutte le misure e con una misura ogni 24 minuti.',
            'Confronta l’errore delle tre regole con una misura ogni 48 minuti e spiega perché l’errore non decresce in modo regolare.',
            'Individua nel grafico del profilo le nubi che le misure conservate non colgono.',
        ],
        limitations=['Giornata sintetica: l’irradianza in cielo sereno è una funzione liscia del tempo e le nubi hanno forma gaussiana; le nubi reali hanno bordi irregolari e durate molto variabili.'],
        sources=[
            dict(label='NREL 2024 · Best practices handbook for solar resource data, quarta edizione', url='https://nrel.gov/docs/fy24osti/88300.pdf'),
            dict(label='IEA PVPS · Handbook dei dati della risorsa solare', url='https://iea-pvps.org/key-topics/best-practices-handbook-for-the-collection-and-use-of-solar-resource-data-for-solar-energy-applications-third-edition/'),
        ],
        names=dict(x='ora', yexpr='observations$irradianza_Wm2', fattore='0.0036', iunit='MJ/m²', xunit='h',
                   dx='0,08 ore, cioè 4,8 minuti', passonome='Intervallo fra le misure [h]', stimanome='Energia stimata [MJ/m²]', ycol='irradianza_Wm2',
                   titolo1='Irradianza globale durante la giornata', xlab='Ora locale', ylab='Irradianza [W/m²]',
                   passolab='Intervallo fra le misure [h]', g1extra='', xname='l’ora', xdel='dell’ora', yname='l’irradianza'),
        observe={'3': 'Con misure ogni 10 minuti o meno l’errore resta sotto lo 0,5% per tutte le regole. Oltre questo intervallo gli errori crescono e variano senza un andamento regolare: con una misura ogni 48 minuti i trapezi sbagliano del [[v4|Errore relativo [%]]]%, con una ogni 4 ore del [[v6|Errore relativo [%]]]%, perché il risultato dipende da quali misure cadono sulle nubi.'},
        interpretation=['Con tutte le misure l’energia della giornata vale [[v0|Riferimento con tutti i punti]] MJ/m². Con una misura ogni 24 minuti i trapezi danno [[v0|Energia stimata [MJ/m²]]] MJ/m², con un errore relativo pari a [[v0|Errore relativo [%]]]%; con i trapezi l’errore resta sotto l’1% fino a una misura ogni 19,2 minuti. Le nubi durano pochi minuti e una registrazione rada le coglie per caso: per questo l’errore non decresce in modo regolare con il passo, e Simpson, costruito per funzioni lisce, perde il suo vantaggio, con un errore del [[v7|Errore relativo [%]]]% per una misura ogni 48 minuti.'],
        variants=[{'passo': '50'}, {'metodo': 'simpson', 'passo': '10'}],
        gen=dict(forma='irradianza', x0=4, x1=20, picco=920, nubi_t=[11.2, 13.6, 15.1], nubi_a=[0.55, 0.7, 0.4], nubi_w=[0.15, 0.1, 0.2], rumore=0.005),
        columns=dict(ora='ora locale, ore decimali', irradianza_Wm2='irradianza globale orizzontale, W/m²'),
        dataset='Giornata sintetica di irradianza globale con tre passaggi di nubi',
        processing=['Irradianza in cielo sereno 920 · sin(πu)^1,25 W/m², con u frazione del periodo fra le 4 e le 20.', 'Tre nubi gaussiane centrate alle 11,2, 13,6 e 15,1 h, con attenuazione massima 55%, 70% e 40% e deviazione standard 0,15, 0,10 e 0,20 h.', 'Errore di misura relativo gaussiano con deviazione standard 0,5%.'],
        limits=['Nessuna componente diretta e diffusa separata; nessun errore di coseno dello strumento.'],
    ),
    'T00-e': dict(
        planet='Aster e', family='forest', seed=12,
        title='Il carbonio organico nel suolo di una foresta di Aster e',
        question='Quanto carbonio organico contiene il primo metro di suolo, e quanto cambia la stima con prelievi ogni 2,5, 5 o 12,5 cm?',
        narrative=[
            'Nei suoli forestali il carbonio organico si concentra negli orizzonti superficiali, dove si accumula e si decompone la lettiera. Lo stock in una colonna di suolo, in kg di carbonio per metro quadrato, è l’integrale lungo la profondità della densità di carbonio, prodotto della concentrazione per la densità apparente del suolo.',
            'Il profilo di Aster e è stato campionato ogni 0,5 cm fino a 1 m, per 201 livelli. I primi 6 cm appartengono all’orizzonte organico, ricco di carbonio; più in basso la densità di carbonio decresce in modo esponenziale fino a un valore di fondo.',
            'I protocolli di campionamento usano strati spessi diversi centimetri. L’indagine valuta l’effetto della distanza fra i prelievi sulla stima dello stock e il ruolo del limite netto fra l’orizzonte organico e il suolo minerale.',
        ],
        steps=[
            'Calcola lo stock con tutti i livelli e con un prelievo ogni 2,5 cm.',
            'Confronta le tre regole con prelievi ogni 2,5 e ogni 5 cm.',
            'Osserva nel profilo dove cadono i prelievi conservati rispetto al limite dell’orizzonte organico.',
        ],
        limitations=['Profilo sintetico con un limite dell’orizzonte organico largo circa un centimetro; nei suoli reali pietre e radici rendono la densità di carbonio irregolare anche fra livelli vicini.'],
        sources=[
            dict(label='FAO 2020 · GSOC MRV Protocol, carbonio organico del suolo', url='https://www.fao.org/fileadmin/user_upload/GSP/MRV/GSP_MRV_Protocol_A4_EN_002.pdf'),
            dict(label='Metodo di calcolo e profondità di campionamento degli stock di carbonio (PMC)', url='https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10811869/'),
        ],
        names=dict(x='profondita_cm', yexpr='observations$carbonio_kgm3', fattore='0.01', iunit='kg/m²', xunit='cm',
                   dx='0,5 cm', passonome='Distanza fra i prelievi [cm]', stimanome='Stock stimato [kg/m²]', ycol='carbonio_kgm3',
                   titolo1='Densità di carbonio organico lungo il profilo', xlab='Profondità [cm]', ylab='Carbonio organico [kg/m³]',
                   passolab='Distanza fra i prelievi [cm]', g1extra='', xname='la profondità', xdel='della profondità', yname='la densità di carbonio organico'),
        observe={'3': 'Con prelievi fino a 2 cm le tre regole restano entro lo 0,8% del riferimento. Con prelievi ogni 2,5 cm i trapezi sbagliano dello [[v0|Errore relativo [%]]]% e il punto medio del [[v2|Errore relativo [%]]]%: il risultato dipende dalla posizione dei prelievi rispetto al limite dell’orizzonte organico, a 6 cm.'},
        interpretation=['Lo stock del primo metro vale [[v0|Riferimento con tutti i punti]] kg/m². Con un prelievo ogni 2,5 cm i trapezi danno [[v0|Stock stimato [kg/m²]]] kg/m², Simpson [[v1|Stock stimato [kg/m²]]] e il punto medio [[v2|Stock stimato [kg/m²]]]. Il punto medio rappresenta l’intervallo fra 5 e 10 cm con la misura a 7,5 cm, già nel suolo minerale, e perde il tratto ricco di carbonio fra 5 e 6 cm; i trapezi usano anche la misura a 5 cm, ancora nell’orizzonte organico. Davanti a un limite netto la posizione dei prelievi conta più dell’ordine teorico della regola.', 'Con prelievi ogni 5 cm l’errore dei trapezi sale al [[v4|Errore relativo [%]]]%, con prelievi ogni 12,5 cm vale [[v3|Errore relativo [%]]]%: l’errore non cresce in modo monotono con la distanza fra i prelievi, perché dipende da dove i prelievi cadono rispetto al limite.'],
        gen=dict(forma='carbonio', x0=0, x1=100, top=95, spessore_o=6, c0=28, scala=22, fondo=2, rumore=0.01),
        columns=dict(profondita_cm='profondità del livello, cm', carbonio_kgm3='densità di carbonio organico, kg/m³'),
        dataset='Profilo sintetico di carbonio organico di un suolo forestale, 201 livelli fino a 1 m',
        processing=['Orizzonte organico: contributo di 95 kg/m³ fino a 6 cm, con transizione logistica di scala 0,6 cm.', 'Suolo minerale: 28 exp(−z/22) + 2 kg/m³.', 'Errore di misura relativo gaussiano con deviazione standard 1%.'],
        limits=['Nessuna frazione grossolana e nessuna variazione laterale; densità apparente già inclusa nella densità di carbonio.'],
    ),
    'T00-f': dict(
        planet='Aster f', family='plains', seed=13,
        title='L’area di un paleoalveo sepolto nella pianura di Aster f',
        question='Con quale distanza fra i sondaggi si stima l’area della sezione del paleoalveo, e perché Simpson non migliora la stima dei trapezi?',
        narrative=[
            'Nelle pianure alluvionali i fiumi abbandonano i propri alvei, che vengono riempiti da sedimenti e sepolti. Le indagini geofisiche, come la tomografia di resistività elettrica, ne ricostruiscono la base lungo un profilo; l’area della sezione serve poi a stimare la portata del fiume antico con le equazioni della paleoidraulica.',
            'Lungo un profilo di 300 m nella pianura di Aster f la profondità della base del riempimento è stata ricostruita ogni 1,5 m. La sezione contiene due canali annidati: un alveo largo 160 m e profondo 4,5 m e, al suo interno, un canale più recente largo 65 m che scende di altri 3 m. I bordi dei canali sono spigoli, dove la pendenza della base cambia bruscamente.',
            'Le regole di integrazione di ordine elevato presuppongono funzioni lisce. L’indagine misura come gli spigoli della sezione limitano la velocità con cui l’errore decresce.',
        ],
        steps=[
            'Calcola l’area con tutte le misure e con un sondaggio ogni 7,5 m.',
            'Confronta l’ordine di convergenza stimato dei trapezi e di Simpson.',
            'Individua nel profilo i bordi dei canali e la loro posizione rispetto ai sondaggi conservati.',
        ],
        limitations=['Base del riempimento sintetica, formata da due archi di parabola; le sezioni ricostruite dalla geofisica hanno incertezze di profondità di decine di centimetri.'],
        sources=[
            dict(label='Rejiba e colleghi 2018 · Struttura di un paleoalveo della Senna, HESS 22', url='https://hess.copernicus.org/articles/22/159/2018/'),
            dict(label='EGU 2024 · Paleoalvei, geofisica e sezioni per la paleoidraulica', url='https://meetingorganizer.copernicus.org/EGU24/EGU24-12508.html'),
        ],
        names=dict(x='distanza_m', yexpr='observations$profondita_m', fattore='1', iunit='m²', xunit='m',
                   dx='1,5 m', passonome='Distanza fra i sondaggi [m]', stimanome='Area stimata [m²]', ycol='profondita_m',
                   titolo1='Base del riempimento del paleoalveo', xlab='Distanza lungo il profilo [m]', ylab='Profondità della base [m]',
                   passolab='Distanza fra i sondaggi [m]', g1extra=' + scale_y_reverse()', xname='la distanza lungo il profilo',
                   xdel='della distanza lungo il profilo', yname='la profondità della base'),
        observe={'3': 'Fino a un sondaggio ogni 15 m le tre regole restano entro l’1,3% del riferimento. Con sondaggi ogni 30 m o più il punto medio peggiora rapidamente, fino al 73% con 5 sondaggi, e anche Simpson resta dietro ai trapezi.'},
        interpretation=['L’area della sezione vale [[v0|Riferimento con tutti i punti]] m². Con un sondaggio ogni 7,5 m le tre regole la stimano con errori simili: [[v0|Errore relativo [%]]]% con i trapezi, [[v1|Errore relativo [%]]]% con Simpson e [[v2|Errore relativo [%]]]% con il punto medio. Gli ordini stimati dai passi più grossolani, [[v0|Ordine di convergenza stimato]] per i trapezi e [[v1|Ordine di convergenza stimato]] per Simpson, restano lontani da 4: ai bordi dei canali la pendenza della base cambia di colpo, e l’errore di una parabola che attraversa uno spigolo decresce soltanto come h². Con sondaggi radi i trapezi, che seguono la spezzata, restano i più affidabili.'],
        gen=dict(forma='paleoalveo', x0=0, x1=300, a1=70, b1=230, h1=4.5, a2=120, b2=185, h2=3, rumore=0.005),
        columns=dict(distanza_m='distanza lungo il profilo, m', profondita_m='profondità della base del riempimento, m'),
        dataset='Profilo sintetico della base di un paleoalveo con due canali annidati',
        processing=['Alveo esterno fra 70 e 230 m, arco di parabola profondo 4,5 m.', 'Canale interno fra 120 e 185 m, profondo altri 3 m.', 'Errore relativo gaussiano con deviazione standard 0,5%.'],
        limits=['Sezione bidimensionale; nessuna incertezza nella posizione dei bordi.'],
    ),
}
