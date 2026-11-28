# M15 · Riproducibilità: contratto sui dati, universi di scelte, valore archiviato e bootstrap ripetuto con più semi.
CODE = r"""# {{campione}}: ogni riga è una misura con identificativo del campione, gruppo e giudizio di qualità.
# Il contratto conserva le righe nel dominio fisico, {{dominio_testo}}, e calcola {{grandezza}}.
d <- observations
stopifnot(all(c("id", "gruppo", "qualita") %in% names(d)), all(d$gruppo %in% c("{{A}}", "{{B}}")),
          all(d$qualita %in% c("buona", "dubbia")))
valido <- with(d, {{dominio}})
valido[is.na(valido)] <- FALSE
d <- d[valido, ]
d$valore <- with(d, {{calcolo}})
stopifnot(all(is.finite(d$valore)), all(d$valore > 0))

# Ogni universo combina quattro scelte: righe ripetute dello stesso campione, valori anomali, qualità e
# stimatore. La stima è il rapporto fra lo stimatore del gruppo {{B}} e quello del gruppo {{A}}; un universo
# è compatibile con il valore archiviato se ne dista meno della tolleranza relativa.
prepara <- function(d, ripetute, anomali, qualita) {
  if (qualita == "buone") d <- d[d$qualita == "buona", ]
  if (ripetute == "prima") d <- d[!duplicated(d$id), ]
  if (ripetute == "media") d <- aggregate(valore ~ id + gruppo, data = d, FUN = mean)
  if (anomali == "esclusi") {
    z <- ave(log(d$valore), d$gruppo, FUN = function(v) (v - median(v)) / mad(v))
    d <- d[abs(z) <= 3.5, ]
  }
  d
}
stima <- function(v, s) switch(s, media = mean(v), mediana = median(v), geometrica = exp(mean(log(v))))
rapporto <- function(d, s) stima(d$valore[d$gruppo == "{{B}}"], s) / stima(d$valore[d$gruppo == "{{A}}"], s)
U <- expand.grid(ripetute = c("tutte", "prima", "media"), anomali = c("conservati", "esclusi"),
                 qualita = c("tutte", "buone"), stimatore = c("media", "mediana", "geometrica"),
                 stringsAsFactors = FALSE)
U$rapporto <- mapply(function(r, a, q, s) rapporto(prepara(d, r, a, q), s),
                     U$ripetute, U$anomali, U$qualita, U$stimatore)
archiviato <- {{archiviato}}
U$compatibile <- abs(U$rapporto / archiviato - 1) <= p$tolleranza / 100
k <- which(U$ripetute == p$ripetute & U$anomali == p$anomali & U$qualita == p$qualita &
             U$stimatore == p$stimatore)

# Bootstrap entro i gruppi nell'universo scelto, ripetuto con 20 semi consecutivi a partire da p$seed:
# la dispersione dei limiti fra i semi misura quanto il risultato dipende dal seme con p$repliche repliche.
x <- prepara(d, p$ripetute, p$anomali, p$qualita)
a <- x$valore[x$gruppo == "{{A}}"]
b <- x$valore[x$gruppo == "{{B}}"]
mediane <- function(M) {
  S <- matrix(M[order(row(M), M)], nrow(M), byrow = TRUE)
  (S[, (ncol(M) + 1) %/% 2] + S[, ncol(M) %/% 2 + 1]) / 2
}
righe <- function(M) switch(p$stimatore, media = rowMeans(M), mediana = mediane(M),
                            geometrica = exp(rowMeans(log(M))))
limiti <- function(seme) {
  set.seed(seme)
  ra <- righe(matrix(sample(a, p$repliche * length(a), TRUE), p$repliche))
  rb <- righe(matrix(sample(b, p$repliche * length(b), TRUE), p$repliche))
  quantile(rb / ra, c(0.025, 0.975), names = FALSE)
}
L <- t(sapply(p$seed + 0:19, limiti))
metrics <- metric(
  "Righe ricevute" = nrow(observations),
  "Righe fuori dominio" = sum(!valido),
  "Campioni con più righe" = sum(table(d$id) > 1),
  "Valori usati nel gruppo {{A}}" = length(a),
  "Valori usati nel gruppo {{B}}" = length(b),
  "Rapporto {{B}}/{{A}} nell’universo scelto" = f(U$rapporto[k]),
  "Universi esaminati" = nrow(U),
  "Rapporto minimo fra gli universi" = f(min(U$rapporto)),
  "Rapporto massimo fra gli universi" = f(max(U$rapporto)),
  "Universi con rapporto maggiore di 1 [%]" = f(100 * mean(U$rapporto > 1)),
  "Universi compatibili con il valore archiviato" = sum(U$compatibile),
  "Universo scelto compatibile" = if (U$compatibile[k]) "sì" else "no",
  "Limite inferiore al 95%" = f(L[1, 1]),
  "Limite superiore al 95%" = f(L[1, 2]),
  "Deviazione standard del limite inferiore fra 20 semi" = f(sd(L[, 1]), 2),
  "Deviazione standard del limite superiore fra 20 semi" = f(sd(L[, 2]), 2)
)
data <- transform(U, rapporto = round(rapporto, 4))

# Curva delle specificazioni con il valore archiviato; pannello delle scelte di ogni universo nello stesso
# ordine; limiti dell'intervallo bootstrap ottenuti con 20 semi diversi.
U$ordine <- rank(U$rapporto, ties.method = "first")
U$stato <- ifelse(seq_len(nrow(U)) == k, "Universo scelto",
                  ifelse(U$compatibile, "Compatibile con l’archivio", "Altro universo"))
g1 <- ggplot(U, aes(ordine, rapporto, colour = stato)) +
  geom_hline(yintercept = 1, colour = "grey60") +
  geom_hline(yintercept = archiviato, linetype = "dashed", colour = col_geo[2]) +
  geom_point(size = 2.4) +
  scale_colour_manual(values = c("Altro universo" = "grey60", "Compatibile con l’archivio" = col_geo[2],
                                 "Universo scelto" = "#122D3B")) +
  labs(title = "Curva delle specificazioni",
       subtitle = "36 universi in ordine di rapporto · tratteggio: valore archiviato",
       x = "Universo", y = "Rapporto {{B}}/{{A}}", colour = NULL)
voci <- c(ripetute = "Righe ripetute", anomali = "Anomali", qualita = "Qualità", stimatore = "Stimatore")
scelte <- do.call(rbind, lapply(names(voci), function(v)
  data.frame(ordine = U$ordine, voce = paste0(voci[[v]], ": ", U[[v]]), scelto = seq_len(nrow(U)) == k)))
scelte$voce <- factor(scelte$voce, levels = rev(unique(scelte$voce)))
g2 <- ggplot(scelte, aes(ordine, voce, colour = scelto)) + geom_point(shape = 15, size = 2.2) +
  scale_colour_manual(values = c("FALSE" = "grey60", "TRUE" = "#122D3B"), guide = "none") +
  labs(title = "Scelte di ogni universo",
       subtitle = "Stesso ordine della curva · in scuro l’universo scelto", x = "Universo", y = NULL)
semi <- data.frame(seme = rep(p$seed + 0:19, 2), limite = c(L[, 1], L[, 2]),
                   tipo = rep(c("Inferiore", "Superiore"), each = 20))
g3 <- ggplot(semi, aes(seme, limite, colour = tipo)) +
  geom_hline(yintercept = U$rapporto[k], colour = "grey50") + geom_point(size = 2) +
  scale_colour_manual(values = col_geo[1:2]) +
  labs(title = "Limiti al 95% con 20 semi",
       subtitle = paste(p$repliche, "repliche per seme · linea: rapporto stimato"),
       x = "Seme", y = "Rapporto {{B}}/{{A}}", colour = "Limite")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M15',
    prerequisites=['M07', 'M15'],
    preparation='Funzioni con controlli di validità, filtri e aggregazioni di tabelle, bootstrap, uso del seme.',
    formula=r'\begin{gathered}R_u=\dfrac{S_u\!\left(x_B^{(u)}\right)}{S_u\!\left(x_A^{(u)}\right)},\qquad u=1,\dots,36,\qquad S_u\in\{\text{media},\ \text{mediana},\ \text{media geometrica}\}\\ \left|\dfrac{R_u}{R_{\mathrm{arch}}}-1\right|\le\tau,\qquad z_i=\dfrac{\ln x_i-\operatorname{med}(\ln x)}{\operatorname{MAD}(\ln x)},\quad |z_i|>3{,}5\ \Rightarrow\ \text{anomalo}\end{gathered}',
    formulaExplanation='Ogni universo u fissa una combinazione di scelte sui dati, cioè trattamento delle righe ripetute, dei valori anomali e della qualità, e uno stimatore S. R_u è il rapporto fra lo stimatore del gruppo B e quello del gruppo A, calcolato sui dati x^(u) dell’universo. Un universo è compatibile con il valore archiviato R_arch se lo scarto relativo non supera la tolleranza τ. Un valore è anomalo quando il suo logaritmo dista dalla mediana del gruppo più di 3,5 volte la deviazione assoluta mediana, che R scala per renderla confrontabile con una deviazione standard di dati normali.',
    controls=[
        dict(key='ripetute', type='select', label='Righe ripetute dello stesso campione', value='tutte',
             options=[dict(value='tutte', label='Tutte le righe'), dict(value='prima', label='Prima riga di ogni campione'),
                      dict(value='media', label='Media delle righe di ogni campione')]),
        dict(key='anomali', type='select', label='Valori anomali', value='conservati',
             options=[dict(value='conservati', label='Conservati'), dict(value='esclusi', label='Esclusi oltre 3,5 MAD sul logaritmo')]),
        dict(key='qualita', type='select', label='Qualità delle misure', value='tutte',
             options=[dict(value='tutte', label='Tutte le misure'), dict(value='buone', label='Misure di qualità buona')]),
        dict(key='stimatore', type='select', label='Stimatore di ciascun gruppo', value='media',
             options=[dict(value='media', label='Media aritmetica'), dict(value='mediana', label='Mediana'),
                      dict(value='geometrica', label='Media geometrica')]),
        dict(key='repliche', type='number', label='Repliche bootstrap per seme', value=200, min=200, max=2000, step=100),
        dict(key='tolleranza', type='number', label='Tolleranza relativa per il valore archiviato [%]', value=1, min=0.1, max=10, step=0.1),
    ],
    code=CODE,
    limitations=[
        'Le 36 combinazioni coprono soltanto le scelte elencate: la definizione dei gruppi, la soglia degli anomali e il dominio del contratto restano fissi e la curva non ne mostra l’effetto.',
        'Il bootstrap tratta come indipendenti le righe di ciascun gruppo: conservando le righe ripetute dello stesso campione l’intervallo risulta troppo stretto.',
        'La compatibilità con il valore archiviato indica quali universi lo riproducono numericamente e lascia aperta la scelta dell’universo appropriato, che dipende dalla domanda scientifica.',
    ],
    sources=[
        dict(label='Steegen e colleghi 2016 · Increasing transparency through a multiverse analysis, Perspectives on Psychological Science 11', url='https://doi.org/10.1177/1745691616658637'),
        dict(label='Simonsohn, Simmons e Nelson 2020 · Specification curve analysis, Nature Human Behaviour 4', url='https://doi.org/10.1038/s41562-020-0912-z'),
    ],
    reading='Il contratto scarta [[Righe fuori dominio]] righe su [[Righe ricevute]], e [[Campioni con più righe]] campioni compaiono più volte. Nell’universo scelto il rapporto {{B}}/{{A}} vale [[Rapporto {{B}}/{{A}} nell’universo scelto]], con [[Valori usati nel gruppo {{A}}]] valori nel gruppo {{A}} e [[Valori usati nel gruppo {{B}}]] nel gruppo {{B}}; fra i [[Universi esaminati]] universi il rapporto va da [[Rapporto minimo fra gli universi]] a [[Rapporto massimo fra gli universi]] e la quota di universi con rapporto maggiore di 1 è [[Universi con rapporto maggiore di 1 [%]]]%. Con tolleranza del [[p.tolleranza]]% riproducono il valore archiviato, {{archiviato_testo}}, [[Universi compatibili con il valore archiviato]] universi; universo scelto compatibile: [[Universo scelto compatibile]]. L’intervallo bootstrap al 95% va da [[Limite inferiore al 95%]] a [[Limite superiore al 95%]], e fra 20 semi i due limiti hanno deviazioni standard di [[Deviazione standard del limite inferiore fra 20 semi]] e [[Deviazione standard del limite superiore fra 20 semi]].',
    variants=[],
    seed_help='Il seme è il primo dei 20 semi consecutivi con cui si ripete il bootstrap.',
    guide=dict(
        introduction='Un risultato riproducibile dichiara i dati, le scelte e il seme che lo hanno prodotto. La soluzione applica un contratto di validità alle righe, ripete la stima in tutti gli universi definiti da quattro scelte ragionevoli, cerca quelli che riproducono un valore archiviato entro una tolleranza dichiarata e misura quanto i limiti di un intervallo bootstrap cambiano con il seme.',
        hints=[
            'Due righe con lo stesso identificativo rappresentano due campioni indipendenti?',
            'Se un valore archiviato ha due cifre decimali, quale tolleranza relativa serve per riprodurlo?',
            'Quante repliche bootstrap servono perché la seconda cifra decimale di un limite resti stabile cambiando seme?',
        ],
        stages=[
            dict(title='Applicare il contratto ai dati', blocks=[0],
                 explanation='Il codice controlla che esistano le colonne id, gruppo e qualita con i valori ammessi, conserva le righe che rispettano il dominio fisico, trattando come non valide le condizioni non valutabili, e calcola {{grandezza}}. Una seconda verifica impone valori finiti e positivi, necessari per logaritmi e rapporti.',
                 observe='Il contratto scarta [[v0|Righe fuori dominio]] righe su [[v0|Righe ricevute]].'),
            dict(title='Costruire gli universi', blocks=[1],
                 explanation='prepara applica nell’ordine il filtro di qualità, il trattamento delle righe ripetute e l’esclusione degli anomali, calcolata sul logaritmo entro ciascun gruppo con mediana e deviazione assoluta mediana. expand.grid elenca le 36 combinazioni di scelte e mapply calcola il rapporto in ciascuna. Il confronto con il valore archiviato usa uno scarto relativo, adatto a una grandezza adimensionale.',
                 observe='Fra i [[v0|Universi esaminati]] universi il rapporto va da [[v0|Rapporto minimo fra gli universi]] a [[v0|Rapporto massimo fra gli universi]].'),
            dict(title='Ripetere il bootstrap con semi diversi', blocks=[2],
                 explanation='Nell’universo scelto il bootstrap ricampiona separatamente i due gruppi; ogni riga delle matrici è un campione ricampionato, e righe calcola lo stimatore riga per riga; mediane ordina tutti i valori in una sola chiamata a order, per riga e poi per valore, e legge le posizioni centrali. La funzione limiti fissa il seme prima di ogni ripetizione, per cui lo stesso seme restituisce gli stessi limiti; i 20 semi consecutivi mostrano la variabilità dovuta al numero finito di repliche.',
                 observe='Con i parametri iniziali i limiti hanno, fra i 20 semi, deviazioni standard di [[v0|Deviazione standard del limite inferiore fra 20 semi]] e [[v0|Deviazione standard del limite superiore fra 20 semi]].'),
            dict(title='Rappresentare universi, scelte e semi', blocks=[3],
                 explanation='La curva delle specificazioni ordina i 36 rapporti e distingue l’universo scelto e quelli compatibili con il valore archiviato. Il pannello delle scelte, nello stesso ordine, indica le scelte di ogni universo: simboli raccolti in una parte della curva rivelano la scelta che governa il risultato. Il terzo grafico riporta i due limiti dell’intervallo per ciascuno dei 20 semi.',
                 observe='I punti dei due limiti oscillano attorno a valori stabili, con escursioni che dipendono dal numero di repliche.'),
        ],
        interpretation=[],
        alternatives=[
            'Il pacchetto specr costruisce e rappresenta curve delle specificazioni per modelli di regressione con molte scelte.',
            'Il pacchetto renv registra le versioni dei pacchetti di un progetto e permette di ricostruire lo stesso ambiente su un altro calcolatore.',
            'Un piano di analisi registrato prima di esaminare i dati fissa le scelte in anticipo e riduce il numero di universi da giustificare.',
        ],
        pitfalls=[
            'Riportare soltanto l’universo con il risultato più netto: la curva delle specificazioni mostra quanto quel valore rappresenti le alternative ragionevoli.',
            'Confrontare un valore ricalcolato con uno arrotondato usando una tolleranza più piccola dell’errore di arrotondamento.',
            'Contare come campioni indipendenti le rianalisi dello stesso campione: le righe ripetute pesano due volte nello stimatore e restringono l’intervallo bootstrap.',
        ],
    ),
)

WORLDS = {
    'M15-b': dict(
        planet='Lumen b', family='volcanic', seed=15021,
        title='Il rapporto CO₂/SO₂ di un bollettino vulcanico di Lumen b',
        question='Quali scelte di analisi riproducono l’aumento del rapporto CO₂/SO₂ riportato nel bollettino di crisi di Lumen b, e quanto varia l’aumento fra le scelte ragionevoli?',
        narrative=[
            'Una stazione Multi-GAS sul bordo del cratere di Lumen b misura le concentrazioni di CO₂ e SO₂ nel pennacchio. Il bollettino emesso durante la crisi riportava un rapporto CO₂/SO₂ pari a 2,51 volte quello della quiete precedente. L’archivio ricevuto unisce i file di due registratori, con alcune acquisizioni copiate due volte, e contiene righe con SO₂ nullo per un guasto del sensore.',
            'A. Aiuppa e colleghi, con due anni di misure in tempo reale sull’Etna, hanno mostrato che l’aumento del rapporto CO₂/SO₂ permette di riconoscere il degassamento del magma in risalita prima delle eruzioni. Nel generatore le acquisizioni con pennacchio diluito, segnalate come dubbie, hanno SO₂ vicino al limite di rivelabilità e un rapporto più alto dell’80%.',
            'Il rapporto tipico raddoppia, da 3 a 6, fra quiete e crisi, e due acquisizioni della crisi contengono picchi tre volte e mezzo più alti. L’indagine ricostruisce le scelte che riproducono il bollettino e valuta la stabilità dell’aumento fra i 36 universi.',
        ],
        steps=[
            'Leggi il rapporto nell’universo iniziale e il numero di universi compatibili con il valore del bollettino.',
            'Conserva le misure di qualità buona ed esamina come cambia il rapporto.',
            'Confronta la variabilità dei limiti fra i semi con 200 e con 2000 repliche.',
        ],
        limitations=['Campione sintetico: le acquisizioni reali del Multi-GAS formano serie temporali correlate, mentre qui ogni riga è indipendente.'],
        sources=[dict(label='Aiuppa e colleghi 2007 · Forecasting Etna eruptions by real-time observation of volcanic gas composition, Geology 35', url='https://doi.org/10.1130/G24149A.1')],
        names=dict(campione='Acquisizioni del Multi-GAS', dominio_testo='con CO2 e SO2 positivi', grandezza='il rapporto CO2/SO2',
                   A='quiete', B='crisi', dominio='co2 > 0 & so2 > 0', calcolo='co2 / so2', archiviato='2.51', archiviato_testo='2,51'),
        variants=[dict(qualita='buone'), dict(qualita='buone', anomali='esclusi', stimatore='mediana'), dict(repliche=2000)],
        observe={'3': 'La curva sale da circa 1,7 a circa 2,6, con un salto fra 1,86 e 2,04; il valore del bollettino cade fra gli universi più alti, calcolati tutti con la media aritmetica. Nel pannello le misure di qualità buona e l’esclusione degli anomali si concentrano a sinistra, e fra i semi il limite superiore oscilla più del limite inferiore.'},
        interpretation=[
            'Il bollettino si riproduce entro l’1% in [[v0|Universi compatibili con il valore archiviato]] universi, tutti con la media aritmetica e con le acquisizioni copiate contate due volte; l’universo iniziale vale [[v0|Rapporto crisi/quiete nell’universo scelto]]. L’aumento è robusto nel segno, perché tutti gli universi superano 1, mentre la sua entità va da [[v0|Rapporto minimo fra gli universi]] a [[v0|Rapporto massimo fra gli universi]]. Nel generatore il rapporto tipico raddoppia, e il valore 2,51 dipende soprattutto dai due picchi della crisi, che la media aritmetica trasmette per intero.',
            'Conservando le sole misure di qualità buona la media resta [[v1|Rapporto crisi/quiete nell’universo scelto]], perché i due picchi restano nei dati. Con il pennacchio diluito incluso, la distanza dei picchi dalla mediana, misurata in deviazioni assolute mediane, rimane sotto la soglia di 3,5, e l’esclusione degli anomali li conserva; fra le misure buone la superano, e con anomali esclusi e mediana il rapporto scende a [[v2|Rapporto crisi/quiete nell’universo scelto]], con un intervallo da [[v2|Limite inferiore al 95%]] a [[v2|Limite superiore al 95%]] che comprende il raddoppio del generatore. Le scelte interagiscono: l’effetto di un filtro dipende da quelli applicati prima.',
            'Con 200 repliche i limiti dell’intervallo iniziale cambiano fra i semi con deviazioni standard di [[v0|Deviazione standard del limite inferiore fra 20 semi]] e [[v0|Deviazione standard del limite superiore fra 20 semi]]; con 2000 repliche scendono a [[v3|Deviazione standard del limite inferiore fra 20 semi]] e [[v3|Deviazione standard del limite superiore fra 20 semi]], meno di un terzo, in accordo con un errore che decresce come l’inverso della radice del numero di repliche. Il limite superiore varia di più perché la distribuzione bootstrap del rapporto ha la coda destra più lunga. L’intervallo resta comunque troppo stretto finché le acquisizioni copiate contano come osservazioni distinte.',
        ],
        gen=dict(tipo='rapporto', gruppi=['quiete', 'crisi'], prefissi=['Q', 'C'], n=[80, 30], meanlog=[1.0986, 1.7918], sdlog=[0.35, 0.35],
                 dubbie=[0.15, 0.35], distorsione=1.8, anomali=[0, 2], fattore=3.5, soglia=0, ripetuti=['quiete', 'crisi'], prob=0.1,
                 rumore=0, invalidi=4, so2=5, diluizione=0.15),
        columns=dict(id='identificativo dell’acquisizione', gruppo='periodo: quiete oppure crisi', qualita='buona oppure dubbia (pennacchio diluito)',
                     co2='CO₂ in eccesso sul fondo atmosferico, ppm', so2='SO₂, ppm'),
        dataset='Archivio sintetico di acquisizioni del Multi-GAS con righe copiate e righe fuori dominio',
        processing=['Rapporto CO₂/SO₂ lognormale con mediana 3 in quiete (80 acquisizioni) e 6 in crisi (30), deviazione standard logaritmica 0,35.',
                    'Acquisizioni dubbie con probabilità 15% in quiete e 35% in crisi: rapporto moltiplicato per 1,8 e SO₂ ridotto a 0,15 volte.',
                    'Due picchi della crisi moltiplicati per 3,5; ogni acquisizione copiata una seconda volta con probabilità 10%; 4 righe con SO₂ nullo.'],
        limits=['Acquisizioni indipendenti, nessuna deriva dei sensori.'],
    ),
    'M15-c': dict(
        planet='Lumen c', family='acid', seed=15031,
        title='L’acidità delle piogge di Lumen c dopo la chiusura di una fonderia',
        question='Le piogge di Lumen c sono diventate meno acide dopo la chiusura della fonderia, e quanto dipende la risposta dallo stimatore e dal trattamento degli episodi estremi?',
        narrative=[
            'Un collettore di sola deposizione umida raccoglie la pioggia a valle di una fonderia di solfuri di Lumen c, chiusa a metà del periodo di misura. Per ogni campione il laboratorio misura il pH, e la concentrazione di ioni idrogeno, in µmol/L, vale 10 elevato a 6 − pH. Una relazione precedente, ottenuta dalla media dei pH, riportava per il periodo successivo alla chiusura un rapporto di 0,66 rispetto al precedente.',
            'Il manuale del programma GAW dell’Organizzazione meteorologica mondiale usa il bilancio fra cationi e anioni come criterio di qualità dei campioni di pioggia; nell’archivio i campioni che lo violano sono segnalati come dubbi. I campioni con pH inferiore a 4 sono stati rianalizzati per conferma, e la seconda analisi compare come riga aggiuntiva.',
            'Nel generatore la concentrazione tipica scende da 40 a 25 µmol/L, mentre quattro episodi successivi alla chiusura, dovuti a nebbie acide portate dal vento da un vulcano, sono venti volte più acidi. La media aritmetica degli ioni idrogeno e la media dei pH, che corrisponde alla media geometrica, rispondono in modo diverso a questi episodi. L’indagine verifica se il segno della variazione resta lo stesso nei 36 universi.',
        ],
        steps=[
            'Leggi il rapporto con la media aritmetica e la quota di universi con rapporto maggiore di 1.',
            'Passa alla media geometrica e verifica la compatibilità con il valore della relazione.',
            'Escludi gli anomali e confronta il rapporto con quello ottenuto conservandoli.',
        ],
        limitations=['Campione sintetico: i campioni hanno peso uguale, mentre le sintesi della chimica delle precipitazioni usano di solito medie pesate sul volume di pioggia.'],
        sources=[dict(label='WMO GAW Report 160 · Manual for the GAW Precipitation Chemistry Programme, 2004', url='https://apps.dtic.mil/sti/pdfs/ADA442512.pdf')],
        names=dict(campione='Campioni di pioggia', dominio_testo='con pH compreso fra 2 e 9', grandezza='la concentrazione di ioni idrogeno in µmol/L',
                   A='prima', B='dopo', dominio='ph > 2 & ph < 9', calcolo='10^(6 - ph)', archiviato='0.66', archiviato_testo='0,66'),
        variants=[dict(stimatore='geometrica'), dict(anomali='esclusi'), dict(stimatore='geometrica', tolleranza=3), dict(stimatore='mediana')],
        observe={'3': 'La curva sale da circa 0,5 a circa 1,2 e supera 1 soltanto nei quattro universi più alti, tutti con la media aritmetica e gli anomali conservati; il valore della relazione cade a metà della curva. Fra i semi il limite inferiore dell’universo iniziale varia fra circa 0,6 e 0,7, quello superiore fra circa 1,5 e 1,75.'},
        interpretation=[
            'Con la media aritmetica degli ioni idrogeno il rapporto vale [[v0|Rapporto dopo/prima nell’universo scelto]]: le piogge successive alla chiusura risultano in media più acide, con un intervallo da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]] che comprende 1. Il risultato dipende da quattro episodi: soltanto 4 universi su 36 superano 1, e usano tutti la media aritmetica con gli anomali conservati.',
            'La media geometrica, equivalente alla media dei pH, riproduce la relazione con [[v1|Rapporto dopo/prima nell’universo scelto]] e un intervallo da [[v1|Limite inferiore al 95%]] a [[v1|Limite superiore al 95%]]. Con tolleranza dell’1% l’universo compatibile è uno solo, con tolleranza del 3% diventano [[v3|Universi compatibili con il valore archiviato]]: un valore arrotondato si riproduce soltanto dichiarando la tolleranza del confronto. Escludendo gli anomali la media aritmetica scende a [[v2|Rapporto dopo/prima nell’universo scelto]], e la mediana dà [[v4|Rapporto dopo/prima nell’universo scelto]].',
            'Le due famiglie di stimatori rispondono a domande diverse. Con campioni di volume uguale la media aritmetica degli ioni idrogeno è proporzionale all’acidità complessiva depositata, a cui gli episodi contribuiscono davvero; media geometrica e mediana descrivono la pioggia tipica, che nel generatore passa da 40 a 25 µmol/L. Escludere gli episodi come anomali cancella un fenomeno reale: l’universo si sceglie a partire dalla domanda, e la curva delle specificazioni rende visibile quanto la conclusione ne dipenda.',
        ],
        gen=dict(tipo='ph', gruppi=['prima', 'dopo'], prefissi=['P', 'D'], n=[60, 60], meanlog=[3.689, 3.219], sdlog=[0.7, 0.7],
                 dubbie=[0.15, 0.15], distorsione=1.3, anomali=[0, 4], fattore=20, soglia=100, ripetuti=['prima', 'dopo'], prob=0.8,
                 rumore=0.05, invalidi=3),
        columns=dict(id='identificativo del campione', gruppo='periodo rispetto alla chiusura: prima oppure dopo',
                     qualita='buona oppure dubbia (bilancio ionico fuori dai limiti)', ph='pH del campione; 0 indica un elettrodo guasto'),
        dataset='Archivio sintetico di campioni di pioggia con rianalisi di conferma e righe fuori dominio',
        processing=['Ioni idrogeno lognormali con mediana 40 µmol/L prima della chiusura e 25 µmol/L dopo, 60 campioni per periodo, deviazione standard logaritmica 0,7.',
                    'Campioni dubbi con probabilità 15%, con concentrazione moltiplicata per 1,3; quattro episodi dopo la chiusura moltiplicati per 20.',
                    'Campioni sopra 100 µmol/L rianalizzati con probabilità 80% ed errore relativo del 5%; pH = 6 − log10 della concentrazione, arrotondato a 0,01; 3 righe con pH 0.'],
        limits=['Nessuna dipendenza fra piogge consecutive, nessuna stagionalità.'],
    ),
    'M15-e': dict(
        planet='Lumen e', family='gaia', seed=15051,
        title='I nitrati nei pozzi di Lumen e e le analisi di conferma',
        question='Di quante volte la concentrazione di nitrato nei pozzi sotto i campi coltivati di Lumen e supera quella dei pozzi sotto il bosco, e perché un rapporto precedente indicava un valore più alto?',
        narrative=[
            'In una pianura di Lumen e quaranta pozzi attingono la falda sotto campi coltivati e quaranta sotto il bosco. Un rapporto precedente indicava nei pozzi dei campi una concentrazione media di nitrato pari a 3,64 volte quella dei pozzi del bosco.',
            'Nell’Unione europea la direttiva sulle acque sotterranee e quella sulle acque potabili fissano per il nitrato una concentrazione massima di 50 mg/L, e il laboratorio ha ripetuto per conferma le analisi dei campioni sopra questa soglia, aggiungendo all’archivio una seconda riga con lo stesso identificativo. Le tabelle statunitensi dei tempi di conservazione indicano per il nitrato 48 ore fra prelievo e analisi nei campioni refrigerati; i campioni analizzati oltre questo limite sono segnalati come dubbi.',
            'Nel generatore la concentrazione tipica è di circa 10 mg/L sotto il bosco e di circa 37 mg/L sotto i campi, e i campioni dubbi perdono il 20% del nitrato. L’indagine identifica le scelte che riproducono il rapporto precedente e ne misura l’effetto.',
        ],
        steps=[
            'Leggi il numero di campioni con più righe e il rapporto nell’universo iniziale.',
            'Conserva una riga per campione, la prima oppure la media, e confronta il rapporto.',
            'Osserva nel pannello delle scelte quale scelta accomuna gli universi compatibili con il rapporto precedente.',
        ],
        limitations=['Campione sintetico: ogni pozzo contribuisce con un solo prelievo, e i pozzi sono indipendenti.'],
        sources=[
            dict(label='Agenzia europea dell’ambiente · Nitrate in groundwater, indicatore dell’8° programma d’azione', url='https://www.eea.europa.eu/ims/nitrate-in-groundwater-8th-eap'),
            dict(label='Connecticut DEEP · Contenitori, conservazione e tempi massimi di attesa dei campioni', url='https://portal.ct.gov/-/media/deep/water_regulating_and_discharges/industrial_wastewater/requiredcontainerspreservationtechniquesandholdingtimespdf.pdf'),
        ],
        names=dict(campione='Analisi dei nitrati', dominio_testo='con nitrato positivo', grandezza='la concentrazione di nitrato in mg/L',
                   A='bosco', B='campi', dominio='nitrato > 0', calcolo='nitrato', archiviato='3.64', archiviato_testo='3,64'),
        variants=[dict(ripetute='prima'), dict(ripetute='media', stimatore='mediana')],
        observe={'3': 'La curva ha due livelli: gli universi che conservano tutte le righe stanno fra 3,64 e 3,77, gli altri fra 3,24 e 3,38, e tutti i punti compatibili con il rapporto precedente appartengono al primo livello. Nel pannello le righe ripetute conservate occupano soltanto la parte destra della curva.'},
        interpretation=[
            'Sei campioni dei campi compaiono due volte, perché superavano 50 mg/L e sono stati rianalizzati. Conservando tutte le righe il rapporto vale [[v0|Rapporto campi/bosco nell’universo scelto]] e riproduce il valore precedente; con una sola riga per campione scende a [[v1|Rapporto campi/bosco nell’universo scelto]] con la prima analisi e a [[v2|Rapporto campi/bosco nell’universo scelto]] con la media delle due analisi e la mediana. Gli [[v0|Universi compatibili con il valore archiviato]] universi compatibili conservano tutti le righe ripetute: il rapporto precedente contava le analisi di conferma come pozzi distinti.',
            'Le righe ripetute raddoppiano il peso proprio dei valori più alti, e lo spostamento riguarda ogni stimatore: anche mediana e media geometrica crescono quando le si conserva. Il bootstrap con tutte le righe tratta le seconde analisi come osservazioni indipendenti, per cui il suo intervallo, da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]], poggia su 45 valori dei campi, mentre i pozzi analizzati sono 39. Il filtro di qualità sposta il rapporto di meno di un decimo, perché i campioni dubbi compaiono in entrambi i gruppi.',
        ],
        gen=dict(tipo='semplice', gruppi=['bosco', 'campi'], prefissi=['B', 'C'], n=[40, 40], meanlog=[2.3, 3.6], sdlog=[0.45, 0.45],
                 dubbie=[0.2, 0.2], distorsione=0.8, anomali=[0, 0], fattore=1, soglia=50, ripetuti=['bosco', 'campi'], prob=0.9,
                 rumore=0.03, invalidi=2, cifre=1),
        columns=dict(id='identificativo del pozzo', gruppo='uso del suolo: bosco oppure campi', qualita='buona oppure dubbia (analisi oltre 48 ore)',
                     nitrato='nitrato, mg/L; −1 indica un campione non analizzato'),
        dataset='Archivio sintetico di analisi dei nitrati in 80 pozzi con analisi di conferma',
        processing=['Nitrato lognormale con mediana 10 mg/L sotto il bosco e 37 mg/L sotto i campi, 40 pozzi per gruppo, deviazione standard logaritmica 0,45.',
                    'Campioni dubbi con probabilità 20%, con nitrato moltiplicato per 0,8.',
                    'Campioni sopra 50 mg/L rianalizzati con probabilità 90% ed errore relativo del 3%; valori arrotondati a 0,1 mg/L; 2 righe con il codice −1.'],
        limits=['Nessun errore sistematico fra le due analisi dello stesso campione.'],
    ),
    'M15-f': dict(
        planet='Lumen f', family='temperate', seed=15061,
        title='La densità apparente dei suoli a sodo e arati di Lumen f',
        question='Il suolo non lavorato di Lumen f è più denso di quello arato in tutti gli universi di analisi, e con quale tolleranza si riproduce il valore di 1,04 riportato in un archivio?',
        narrative=[
            'In una pianura temperata di Lumen f si confrontano campi arati ogni anno e campi lasciati a sodo. Da ogni campo si preleva un cilindro di suolo di circa 100 cm³, si pesa il suolo seccato in stufa e si calcola la densità apparente come massa divisa per volume. Un archivio riporta per il rapporto fra sodo e arato il valore 1,04, con due cifre decimali.',
            'Una scheda di divulgazione della Oklahoma State University ricorda che il suolo umido può compattarsi durante il prelievo e che i campioni con segni di compattazione vanno scartati; nell’archivio questi cilindri sono segnalati come dubbi. Tre righe hanno volume nullo per un errore di importazione, e alcune pesate compaiono due volte.',
            'Nel generatore la densità tipica è 1,25 g/cm³ nei campi arati e 1,35 g/cm³ in quelli a sodo, e i cilindri compattati risultano più densi del 6%. L’indagine valuta la stabilità del segno fra gli universi, il ruolo della tolleranza nel confronto con un valore arrotondato e la dipendenza dei limiti dal seme.',
        ],
        steps=[
            'Leggi le righe scartate dal contratto e il rapporto nell’universo iniziale.',
            'Riduci la tolleranza allo 0,1% e confronta il numero di universi compatibili.',
            'Confronta la variabilità dei limiti fra i semi con 200 e con 2000 repliche.',
        ],
        limitations=['Campione sintetico: i campi sono indipendenti e il volume dei cilindri varia soltanto per piccoli errori di misura.'],
        sources=[
            dict(label='Oklahoma State University Extension · Basics of soil bulk density, PSS-2287', url='https://extension.okstate.edu/fact-sheets/basics-of-soil-bulk-density.html'),
            dict(label='FAO 2023 · Standard operating procedure for soil bulk density, cylinder method', url='https://doi.org/10.4060/cc7568en'),
        ],
        names=dict(campione='Cilindri di suolo', dominio_testo='con massa e volume positivi', grandezza='la densità apparente in g/cm³',
                   A='arato', B='sodo', dominio='massa > 0 & volume > 0', calcolo='massa / volume', archiviato='1.04', archiviato_testo='1,04'),
        variants=[dict(tolleranza=0.1), dict(qualita='buone'), dict(repliche=2000)],
        observe={'3': 'La curva resta fra 1,02 e 1,05, sempre sopra 1, e si divide in due gruppi: a sinistra gli universi con le sole misure di qualità buona, a destra quelli con tutte le misure. Fra i semi i limiti dell’universo iniziale variano entro circa un centesimo.'},
        interpretation=[
            'Il contratto scarta le [[v0|Righe fuori dominio]] righe con volume nullo, che produrrebbero densità infinite e una media infinita. In tutti i [[v0|Universi esaminati]] universi il rapporto supera 1, da [[v0|Rapporto minimo fra gli universi]] a [[v0|Rapporto massimo fra gli universi]], e il segno della differenza è stabile. Il generatore usa un rapporto di 1,08, vicino al limite superiore dell’intervallo dell’universo iniziale, da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]]: il campione stima un rapporto più basso per effetto della variabilità campionaria.',
            'Con tolleranza dell’1% riproducono il valore archiviato [[v0|Universi compatibili con il valore archiviato]] universi, con tolleranza dello 0,1% nessuno: il valore 1,04 è arrotondato a due cifre, e lo scarto relativo fra un rapporto e la sua versione arrotondata arriva a circa lo 0,5%. Conservando le sole misure di qualità buona il rapporto scende a [[v2|Rapporto sodo/arato nell’universo scelto]], perché i cilindri compattati sono un po’ più frequenti nei campi a sodo, e l’intervallo, da [[v2|Limite inferiore al 95%]] a [[v2|Limite superiore al 95%]], comprende 1.',
            'Con 200 repliche i limiti cambiano fra i semi con deviazioni standard di [[v0|Deviazione standard del limite inferiore fra 20 semi]] e [[v0|Deviazione standard del limite superiore fra 20 semi]], per cui la terza cifra decimale dipende dal seme; con 2000 repliche scendono a [[v3|Deviazione standard del limite inferiore fra 20 semi]] e [[v3|Deviazione standard del limite superiore fra 20 semi]]. Un risultato riproducibile riporta seme e numero di repliche insieme ai limiti, e pubblica un numero di cifre coerente con questa variabilità.',
        ],
        gen=dict(tipo='densita', gruppi=['arato', 'sodo'], prefissi=['A', 'S'], n=[45, 45], meanlog=[0.2231, 0.3001], sdlog=[0.08, 0.08],
                 dubbie=[0.2, 0.2], distorsione=1.06, anomali=[0, 0], fattore=1, soglia=0, ripetuti=['arato', 'sodo'], prob=0.05,
                 rumore=0.01, invalidi=3, volume=100),
        columns=dict(id='identificativo del cilindro', gruppo='lavorazione: arato oppure sodo', qualita='buona oppure dubbia (cilindro compattato)',
                     massa='massa del suolo seccato in stufa, g', volume='volume del cilindro, cm³'),
        dataset='Archivio sintetico di 90 cilindri di suolo con pesate ripetute e volumi nulli',
        processing=['Densità apparente lognormale con mediana 1,25 g/cm³ nei campi arati e 1,35 g/cm³ in quelli a sodo, 45 cilindri per gruppo, deviazione standard logaritmica 0,08.',
                    'Cilindri dubbi con probabilità 20%, con densità moltiplicata per 1,06.',
                    'Volume normale con media 100 cm³ e deviazione standard 0,33 cm³; massa = densità × volume, arrotondata a 0,1 g; pesate ripetute con probabilità 5%; 3 righe con volume nullo.'],
        limits=['Nessuna variazione di umidità fra i campi, nessuna pietrosità.'],
    ),
}
