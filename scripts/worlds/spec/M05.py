# M05 · Stima e incertezza: intervalli analitici e bootstrap, numerosità e copertura simulata.
CODE = r"""# Le prime n misure del registro, raccolte in ordine casuale, formano il campione analizzato;
# l'insieme delle misure fa da popolazione di riferimento per la simulazione della copertura.
tutte <- observations${{y}}
x <- tutte[seq_len(p$n)]
statistica <- if (p$statistica == "media") mean else median
stima <- statistica(x)
livello <- as.numeric(p$livello)
alfa <- 1 - livello

# Intervallo analitico: t di Student per la media; per la mediana, intervallo fra due statistiche
# d'ordine scelte con la distribuzione binomiale, valido senza ipotesi sulla forma dei dati.
analitico <- function(x) {
  n <- length(x)
  if (p$statistica == "media") return(mean(x) + c(-1, 1) * qt(1 - alfa / 2, n - 1) * sd(x) / sqrt(n))
  s <- sort(x)
  j <- max(qbinom(alfa / 2, n, 0.5), 1)
  c(s[j], s[n - j + 1])
}
ic_analitico <- analitico(x)

# Intervallo bootstrap percentile: 2000 ricampionamenti con reinserimento del campione.
B <- 2000
repliche <- replicate(B, statistica(sample(x, replace = TRUE)))
ic_boot <- unname(quantile(repliche, c(alfa / 2, 1 - alfa / 2)))

# Copertura simulata: 400 campioni di n misure estratti dall'insieme completo, contati quando
# l'intervallo analitico contiene la statistica dell'insieme completo.
vero <- statistica(tutte)
coperti <- replicate(400, { y <- sample(tutte, p$n, replace = TRUE); ic <- analitico(y); ic[1] <= vero && vero <= ic[2] })
metrics <- metric(
  "Misure usate" = p$n,
  "Stima [{{unit}}]" = f(stima, 4),
  "Intervallo analitico, limite inferiore [{{unit}}]" = f(ic_analitico[1], 4),
  "Intervallo analitico, limite superiore [{{unit}}]" = f(ic_analitico[2], 4),
  "Intervallo bootstrap, limite inferiore [{{unit}}]" = f(ic_boot[1], 4),
  "Intervallo bootstrap, limite superiore [{{unit}}]" = f(ic_boot[2], 4),
  "Errore standard bootstrap [{{unit}}]" = f(sd(repliche), 3),
  "Valore sull’insieme completo [{{unit}}]" = f(vero, 4),
  "Copertura simulata dell’intervallo analitico" = f(mean(coperti), 3)
)
data <- data.frame(misura = seq_along(x), valore = x)

# Campione con la stima e i due intervalli; distribuzione bootstrap della statistica.
limiti <- data.frame(metodo = c("Analitico", "Bootstrap"), basso = c(ic_analitico[1], ic_boot[1]),
                     alto = c(ic_analitico[2], ic_boot[2]), y = c(-0.04, -0.08))
g1 <- ggplot(data.frame(x = x), aes(x = x)) +
  geom_histogram(aes(y = after_stat(density)), bins = 25, fill = col_geo[1], alpha = 0.55) +
  geom_vline(xintercept = stima, colour = col_geo[2], linewidth = 1) +
  geom_errorbarh(data = limiti, aes(xmin = basso, xmax = alto, y = y * max(density(x)$y), colour = metodo),
                 inherit.aes = FALSE, height = 0, linewidth = 1.6) +
  scale_colour_manual(values = c(Analitico = col_geo[3], Bootstrap = col_geo[4])) +
  labs(title = "{{titolo1}}", subtitle = paste0(p$n, " misure; linea: ", p$statistica, "; barre: intervalli al ", livello * 100, "%"),
       x = "{{xlab}}", y = "Densità")
g2 <- ggplot(data.frame(r = repliche), aes(x = r)) +
  geom_histogram(bins = 40, fill = col_geo[1], alpha = 0.7) +
  geom_vline(xintercept = ic_boot, linetype = 2, colour = col_geo[4]) +
  geom_vline(xintercept = vero, colour = col_geo[2], linewidth = 1) +
  labs(title = paste("Distribuzione bootstrap della", p$statistica),
       subtitle = "Tratteggi: intervallo percentile; linea: valore sull’insieme completo",
       x = "{{xlab}}", y = "Repliche")
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M05',
    prerequisites=['M04', 'M05'],
    preparation='Media, mediana e deviazione standard, distribuzione t di Student, idea di campione e popolazione.',
    formula=r'\begin{gathered}\bar x\pm t_{n-1,\,1-\alpha/2}\,\frac{s}{\sqrt n}\\ \bigl[\hat\theta^{*}_{(\alpha/2)},\ \hat\theta^{*}_{(1-\alpha/2)}\bigr]\end{gathered}',
    formulaExplanation='Il primo è l’intervallo t per la media, con s deviazione standard del campione di n misure. Il secondo è l’intervallo bootstrap percentile, delimitato dai quantili α/2 e 1 − α/2 delle repliche θ̂* della statistica ricalcolata su campioni estratti con reinserimento. Per la mediana l’intervallo analitico usa due statistiche d’ordine, scelte con la distribuzione binomiale di parametro 1/2.',
    controls=[
        dict(key='n', type='number', label='Misure usate', value=0, min=10, max=300, step=1),
        dict(key='statistica', type='select', label='Statistica stimata', value='media',
             options=[dict(value='media', label='Media'), dict(value='mediana', label='Mediana')]),
        dict(key='livello', type='select', label='Livello di confidenza', value='0.95',
             options=[dict(value='0.9', label='90%'), dict(value='0.95', label='95%'), dict(value='0.99', label='99%')]),
    ],
    seed_help='Il seme determina i ricampionamenti bootstrap e i campioni della simulazione della copertura.',
    code=CODE,
    limitations=['La copertura simulata tratta l’insieme delle 300 misure come popolazione: descrive il comportamento del metodo per campioni della numerosità scelta.'],
    sources=[
        dict(label='Hesterberg 2015 · What teachers should know about the bootstrap (arXiv)', url='https://www.arxiv.org/pdf/1411.5279'),
        dict(label='R · documentazione di quantile e sample', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html'),
    ],
    reading='Con [[p.n]] misure e la [[p.statistica]], la stima vale [[Stima [{{unit}}]]] {{unit}}. Al livello [[p.livello]] l’intervallo analitico va da [[Intervallo analitico, limite inferiore [{{unit}}]]] a [[Intervallo analitico, limite superiore [{{unit}}]]] {{unit}}, quello bootstrap da [[Intervallo bootstrap, limite inferiore [{{unit}}]]] a [[Intervallo bootstrap, limite superiore [{{unit}}]]] {{unit}}. Nella simulazione con campioni della stessa numerosità l’intervallo analitico contiene il valore dell’insieme completo, [[Valore sull’insieme completo [{{unit}}]]] {{unit}}, in una frazione [[Copertura simulata dell’intervallo analitico]] dei casi.',
    guide=dict(
        introduction='Una stima senza incertezza non permette confronti. La soluzione calcola la media o la mediana di un campione, costruisce due intervalli di confidenza, analitico e bootstrap, e misura con una simulazione quante volte l’intervallo analitico contiene il valore dell’insieme completo delle misure, per campioni della stessa numerosità.',
        hints=[
            'Come cambia l’ampiezza dell’intervallo t quando il campione quadruplica?',
            'Che cosa rappresenta ciascuna replica bootstrap, e perché i suoi quantili delimitano un intervallo?',
            'Se i dati hanno una coda lunga, media e mediana del campione reagiscono allo stesso modo?',
        ],
        stages=[
            dict(title='Scegliere campione e statistica', blocks=[0],
                 explanation='Le misure sono registrate in ordine casuale: le prime n formano un campione casuale semplice dell’insieme completo. Il codice sceglie la funzione da stimare, media o mediana, e calcola il livello α dell’intervallo.',
                 observe='Con i parametri iniziali il campione contiene [[v0|Misure usate]] misure e la stima vale [[v0|Stima [{{unit}}]]] {{unit}}.'),
            dict(title='Costruire l’intervallo analitico', blocks=[1],
                 explanation='Per la media l’intervallo usa i quantili della t di Student con n − 1 gradi di libertà e l’errore standard s/√n. Per la mediana sceglie le statistiche d’ordine j e n − j + 1, con j dato dal quantile α/2 della binomiale con probabilità 1/2: il numero di misure sotto la mediana vera segue proprio questa distribuzione.',
                 observe='L’intervallo analitico va da [[v0|Intervallo analitico, limite inferiore [{{unit}}]]] a [[v0|Intervallo analitico, limite superiore [{{unit}}]]] {{unit}}.'),
            dict(title='Ricampionare con reinserimento', blocks=[2],
                 explanation='replicate ricalcola 2000 volte la statistica su campioni della stessa numerosità estratti con reinserimento; i quantili α/2 e 1 − α/2 delle repliche delimitano l’intervallo percentile, e la loro deviazione standard stima l’errore standard.',
                 observe='L’intervallo bootstrap va da [[v0|Intervallo bootstrap, limite inferiore [{{unit}}]]] a [[v0|Intervallo bootstrap, limite superiore [{{unit}}]]] {{unit}}, con un errore standard di [[v0|Errore standard bootstrap [{{unit}}]]] {{unit}}.'),
            dict(title='Simulare la copertura', blocks=[3],
                 explanation='Il codice estrae 400 campioni di n misure dall’insieme completo, calcola per ciascuno l’intervallo analitico e conta quante volte contiene la statistica dell’insieme completo. Una frazione vicina al livello scelto indica un metodo affidabile per quella numerosità.',
                 observe='Il valore dell’insieme completo è [[v0|Valore sull’insieme completo [{{unit}}]]] {{unit}}, e l’intervallo analitico lo contiene in una frazione [[v0|Copertura simulata dell’intervallo analitico]] dei campioni simulati.'),
            dict(title='Rappresentare stima e repliche', blocks=[4],
                 explanation='Il primo grafico riporta l’istogramma del campione, la stima e i due intervalli sotto l’asse. Il secondo mostra la distribuzione delle repliche bootstrap con i limiti percentili e il valore dell’insieme completo.',
                 observe=''),
        ],
        interpretation=[],
        alternatives=[
            'L’intervallo bootstrap t, che studentizza ogni replica, e l’intervallo BCa correggono distorsione e asimmetria e hanno coperture più vicine al valore nominale nei campioni piccoli.',
            'Per dati lognormali un intervallo per la media geometrica si ottiene dall’intervallo t dei logaritmi, riportato nelle unità originali con la potenza di 10.',
        ],
        pitfalls=[
            'Nei campioni piccoli l’intervallo bootstrap percentile tende a essere troppo stretto, perché la variabilità delle repliche sottostima quella delle stime.',
            'La copertura simulata usa l’insieme delle misure come popolazione: il suo valore è a sua volta una stima, con la propria incertezza.',
            'Il livello del 95% descrive il metodo applicato a molti campioni; per un singolo intervallo già calcolato il valore vero è dentro oppure fuori.',
        ],
    ),
)

WORLDS = {
    'M05-e': dict(
        planet='Nereide e', family='ocean', seed=5055,
        title='I nitrati nelle acque costiere di Nereide e',
        question='Quanti prelievi servono per stimare la concentrazione media di nitrati con un intervallo affidabile, quando i valori hanno una coda lunga?',
        narrative=[
            'I nitrati sono un nutriente essenziale per il fitoplancton. Nelle acque costiere le loro concentrazioni dipendono dagli apporti dei fiumi e dalle maree e variano molto fra un prelievo e l’altro; le riserve estuarine degli Stati Uniti campionano i nutrienti almeno una volta al mese in quattro o più stazioni ciascuna.',
            'L’archivio di Nereide e contiene 300 prelievi di acqua costiera, registrati in ordine casuale. Nel generatore le concentrazioni seguono una distribuzione lognormale con mediana di 6 µmol/L: la maggior parte dei prelievi è bassa e pochi superano 20 µmol/L.',
            'L’indagine stima media e mediana con campioni di numerosità crescente e confronta intervalli analitici e bootstrap con la loro copertura simulata.',
        ],
        steps=[
            'Stima la media con 20 prelievi e confronta i due intervalli.',
            'Ripeti con 10 e con 300 prelievi e osserva la copertura simulata dell’intervallo t.',
            'Passa alla mediana e confronta stima e intervallo con quelli della media.',
        ],
        limitations=['Prelievi sintetici indipendenti; nelle serie reali i prelievi della stessa stazione e della stessa marea sono correlati e contengono meno informazione indipendente.'],
        sources=[dict(label='NOAA · National Estuarine Research Reserve System, dati di nutrienti e pigmenti', url='https://www.fisheries.noaa.gov/inport/item/47711')],
        names=dict(y='nitrati_umolL', unit='µmol/L', titolo1='Nitrati nei prelievi del campione', xlab='Nitrati [µmol/L]'),
        control_values=dict(n=dict(value=20)),
        variants=[dict(n=10), dict(n=300), dict(statistica='mediana')],
        observe={'4': 'L’istogramma ha una coda lunga a destra, e con 20 prelievi anche la distribuzione bootstrap della media resta asimmetrica.'},
        interpretation=['Con 20 prelievi la media vale [[v0|Stima [µmol/L]]] µmol/L e l’intervallo t al 95% va da [[v0|Intervallo analitico, limite inferiore [µmol/L]]] a [[v0|Intervallo analitico, limite superiore [µmol/L]]] µmol/L. Nella simulazione questo intervallo contiene la media dell’insieme completo, [[v0|Valore sull’insieme completo [µmol/L]]] µmol/L, in una frazione [[v0|Copertura simulata dell’intervallo analitico]] dei campioni, sotto il valore nominale di 0,95; con 10 prelievi la copertura vale [[v1|Copertura simulata dell’intervallo analitico]], con 300 [[v2|Copertura simulata dell’intervallo analitico]]. La coda destra rende asimmetrica la distribuzione della media campionaria, e l’intervallo t, simmetrico, la descrive male nei campioni piccoli. La mediana, [[v3|Stima [µmol/L]]] µmol/L con 20 prelievi, risente meno della coda.'],
        gen=dict(forma='lognormale', N=300, mediana=6, sd=0.35, cifre=2),
        columns=dict(misura='numero progressivo del prelievo, in ordine casuale', nitrati_umolL='concentrazione di nitrati, µmol/L'),
        dataset='Archivio sintetico di 300 prelievi di nitrati in acque costiere',
        processing=['Concentrazioni lognormali con mediana 6 µmol/L e deviazione standard 0,35 in log10.', 'Ordine dei prelievi rimescolato a caso.'],
        limits=['Nessuna dipendenza dalla stazione, dalla stagione o dalla marea.'],
    ),
    'M05-f': dict(
        planet='Nereide f', family='forest', seed=5056,
        title='L’erosione dei versanti boscati di Nereide f',
        question='Di quanto si abbassa in media ogni anno il suolo sotto il bosco di Nereide f, e con quale incertezza?',
        narrative=[
            'I chiodi di erosione sono aste metalliche infisse nel suolo: la variazione della parte sporgente fra due rilievi misura l’abbassamento della superficie, oppure il suo innalzamento dove si deposita materiale. Su versanti forestali della California misure di questo tipo hanno dato abbassamenti medi di 0,3 mm all’anno, saliti fino a 4,6 mm all’anno su versanti in scisto dopo il taglio con trattori.',
            'Sui versanti di Nereide f sono stati letti 300 chiodi. Nel generatore il 90% dei chiodi registra un abbassamento normale con media 0,3 mm all’anno e deviazione standard 0,6 mm, che comprende valori negativi dove il suolo si accumula; il restante 10% cade su piccoli smottamenti e registra abbassamenti maggiori, distribuiti in modo esponenziale con media 3 mm.',
            'La media misura il bilancio complessivo del suolo del versante, la mediana il comportamento del chiodo tipico. L’indagine confronta le due stime e i loro intervalli.',
        ],
        steps=[
            'Stima l’abbassamento medio con 30 chiodi e leggi i due intervalli.',
            'Confronta media e mediana e spiega la loro differenza.',
            'Valuta come cambia la copertura simulata passando da 10 a 300 chiodi.',
        ],
        limitations=['Letture sintetiche prive di errore; nei rilievi reali l’installazione dei chiodi disturba il suolo e altera le prime misure.'],
        sources=[
            dict(label='Erosione superficiale di versanti forestali e tagliati misurata con chiodi (California)', url='https://www.waterboards.ca.gov/water_issues/programs/tmdl/records/region_1/2003/ref1034.pdf'),
            dict(label='Kearney e colleghi 2017 · Migliorare l’uso dei chiodi di erosione (USDA ARS)', url='https://ars.usda.gov/ARSUserFiles/30123025/Kearney/4.%20Kearney_et_al_2017_Improving_the_utility_of_erosion_pins.pdf'),
        ],
        names=dict(y='abbassamento_mm_anno', unit='mm/anno', titolo1='Abbassamento annuo misurato dai chiodi', xlab='Abbassamento [mm/anno]'),
        control_values=dict(n=dict(value=30)),
        variants=[dict(n=10), dict(n=300), dict(statistica='mediana')],
        observe={'4': 'L’istogramma ha un corpo centrato poco sopra lo zero, con valori negativi dove il suolo si accumula, e una coda di chiodi con abbassamenti di diversi millimetri.'},
        interpretation=['Con 30 chiodi l’abbassamento medio vale [[v0|Stima [mm/anno]]] mm/anno, con intervallo t da [[v0|Intervallo analitico, limite inferiore [mm/anno]]] a [[v0|Intervallo analitico, limite superiore [mm/anno]]] mm/anno; la mediana, [[v3|Stima [mm/anno]]] mm/anno, descrive il chiodo tipico e resta più bassa, perché la coda dei piccoli smottamenti sposta la media. Per il bilancio del suolo del versante conta la media, che include gli smottamenti; per il processo diffuso conta la mediana. La copertura simulata dell’intervallo t vale [[v1|Copertura simulata dell’intervallo analitico]] con 10 chiodi e [[v0|Copertura simulata dell’intervallo analitico]] con 30.'],
        gen=dict(forma='pin', N=300, media=0.3, sd=0.6, coda=0.1, scala_coda=3, cifre=2),
        columns=dict(misura='numero progressivo del chiodo, in ordine casuale', abbassamento_mm_anno='abbassamento della superficie, mm all’anno (negativo se il suolo si accumula)'),
        dataset='Letture sintetiche di 300 chiodi di erosione su versanti boscati',
        processing=['90% dei chiodi: abbassamento normale con media 0,3 e deviazione standard 0,6 mm/anno.', '10% dei chiodi: abbassamento esponenziale con media 3 mm/anno.', 'Ordine dei chiodi rimescolato a caso.'],
        limits=['Nessuna dipendenza dalla pendenza o dalla posizione sul versante.'],
    ),
    'M05-b': dict(
        planet='Nereide b', family='gas', seed=5052,
        title='La velocità di una corrente a getto di Nereide b dal moto delle nubi',
        question='Quale stima della velocità del getto resiste alle nubi tracciate in modo errato, e quale incertezza le va associata?',
        narrative=[
            'Sui pianeti giganti la velocità dei venti si misura seguendo le nubi in immagini successive: lo spostamento di una struttura diviso per l’intervallo di tempo dà una velocità. La sonda di discesa della missione Galileo ha misurato su Giove venti di 80–100 m/s al livello delle nubi, in accordo con il tracciamento delle nubi, e le immagini della sonda Cassini hanno fornito il profilo dei venti zonali del pianeta.',
            'Dall’osservatorio in orbita attorno a Nereide b sono state tracciate 300 strutture nuvolose in una corrente a getto. Nel generatore la velocità vera è 140 m/s, con un errore di misura di 8 m/s; l’8% delle strutture è stato confuso con nubi più lente di uno strato sottostante e ha velocità sottostimate di 20–60 m/s.',
            'A questo livello lo studente sceglie la statistica, il numero di misure e il livello dell’intervallo, e ne giustifica la combinazione.',
        ],
        steps=[
            'Confronta media e mediana con 40 misure e con tutte le 300.',
            'Valuta la copertura simulata degli intervalli analitici e il suo significato rispetto ai 140 m/s del generatore.',
            'Scegli e motiva la stima da comunicare, con il suo intervallo.',
        ],
        limitations=['Misure sintetiche indipendenti con una sola velocità vera; nel getto reale la velocità varia con la latitudine e con la quota delle nubi tracciate.'],
        sources=[
            dict(label='Porco e colleghi 2003 · Cassini imaging of Jupiter’s atmosphere, Science 299', url='https://authors.library.caltech.edu/36622'),
            dict(label='Atkinson e colleghi 1998 · Venti di Giove dalla sonda Galileo, Nature', url='https://www.nature.com/articles/41718'),
        ],
        names=dict(y='velocita_ms', unit='m/s', titolo1='Velocità delle strutture tracciate', xlab='Velocità zonale [m/s]'),
        control_values=dict(n=dict(value=40)),
        variants=[dict(n=300), dict(statistica='mediana'), dict(n=300, statistica='mediana')],
        observe={'4': 'L’istogramma mostra un picco attorno a 140 m/s e una coda a sinistra, formata dalle strutture confuse con nubi più lente.'},
        interpretation=['La media delle 300 misure, [[v1|Stima [m/s]]] m/s, è spostata verso il basso dalle strutture confuse, mentre la mediana, [[v3|Stima [m/s]]] m/s, resta più vicina ai 140 m/s del generatore. La copertura simulata riguarda il valore dell’insieme completo, che per la media è già distorto: un intervallo può coprire bene una quantità sbagliata. Con errori di tracciamento asimmetrici la stima da comunicare è la mediana, oppure una media calcolata dopo un criterio di esclusione dichiarato, insieme all’intervallo e alla descrizione del criterio.'],
        gen=dict(forma='venti', N=300, media=140, sd=8, errati=0.08, salto_min=20, salto_max=60, segno=-1, cifre=1),
        columns=dict(misura='numero progressivo della struttura tracciata, in ordine casuale', velocita_ms='velocità zonale misurata, m/s'),
        dataset='Velocità sintetiche di 300 strutture nuvolose tracciate in una corrente a getto',
        processing=['Velocità vera 140 m/s con errore normale di deviazione standard 8 m/s.', 'L’8% delle strutture ha velocità ridotta di un valore uniforme fra 20 e 60 m/s.', 'Ordine delle misure rimescolato a caso.'],
        limits=['Nessuna variazione della velocità con la latitudine o con la quota.'],
    ),
}
