# M12 · Raster e morfometria: grandezza derivata, ordine fra aggregazione e derivazione, sintesi per zona
# con pesi d'area e bootstrap a blocchi.
CODE = r"""# {{oggetti}}: una riga per cella, ordinata per riga e colonna della griglia; ogni cella porta la zona e l'area.
o <- observations[order(observations$riga, observations$colonna), ]
nr <- max(o$riga)
nc <- max(o$colonna)
stopifnot(nrow(o) == nr * nc, !anyNA(o[, c({{colonne}})]))
matrice <- function(v) matrix(v, nr, nc, byrow = TRUE)
base <- lapply(o[, c({{colonne}}), drop = FALSE], matrice)
area <- matrice(o$area)
zona <- matrice(o$zona)

# {{deriva_commento}}
deriva <- function(base, passo) {
{{derivata}}
}

# Aggregazione a blocchi di k x k celle: media pesata con l'area per le grandezze, somma per l'area, zona
# più frequente per l'appartenenza. Le righe e le colonne che avanzano al margine vengono scartate.
k <- p$fattore
r <- (nr %/% k) * k
s <- (nc %/% k) * k
ir <- (row(area)[1:r, 1:s] - 1) %/% k + 1
ic <- (col(area)[1:r, 1:s] - 1) %/% k + 1
blocco <- function(M, w = area) {
  M <- M[1:r, 1:s]
  w <- w[1:r, 1:s]
  ok <- !is.na(M)
  den <- tapply(ifelse(ok, w, 0), list(ir, ic), sum)
  out <- tapply(ifelse(ok, M * w, 0), list(ir, ic), sum) / den
  out[den == 0] <- NA
  unname(out)
}
zona_k <- unname(tapply(zona[1:r, 1:s], list(ir, ic), function(z) names(which.max(table(z)))))
area_k <- unname(tapply(area[1:r, 1:s], list(ir, ic), sum))
uno <- area * 0 + 1
x_k <- blocco(matrice(o$x), uno)
y_k <- blocco(matrice(o$y), uno)
V <- if (p$ordine == "deriva") blocco(deriva(base, {{passo}})) else deriva(lapply(base, blocco), {{passo}} * k)

# Sintesi per zona con medie pesate per l'area. Il bootstrap estrae con reinserimento blocchi di
# p$blocco x p$blocco celle della griglia analizzata: con blocchi di una cella tratta le celle come
# indipendenti, con blocchi più grandi conserva la dipendenza fra celle vicine.
tab <- data.frame(x = as.vector(x_k), y = as.vector(y_k), v = as.vector(V), zona = as.vector(zona_k),
                  area = as.vector(area_k), id = paste((row(V) - 1) %/% p$blocco, (col(V) - 1) %/% p$blocco))
tab <- tab[!is.na(tab$v), ]
tab$id <- as.integer(factor(tab$id))
nb <- max(tab$id)
somma <- function(x, z) {
  sel <- tab$zona == z
  tapply(x[sel], factor(tab$id[sel], levels = seq_len(nb)), sum, default = 0)
}
pesata <- function(z) sum(somma(tab$v * tab$area, z)) / sum(somma(tab$area, z))
svA <- somma(tab$v * tab$area, "{{zA}}")
saA <- somma(tab$area, "{{zA}}")
svB <- somma(tab$v * tab$area, "{{zB}}")
saB <- somma(tab$area, "{{zB}}")
boot <- replicate(999, {
  b <- sample(nb, nb, replace = TRUE)
  sum(svA[b]) / sum(saA[b]) - sum(svB[b]) / sum(saB[b])
})
boot <- boot[is.finite(boot)]
ci <- quantile(boot, c(0.025, 0.975), names = FALSE)
metrics <- metric(
  "Celle analizzate" = nrow(tab),
  "Lato della cella [{{ul}}]" = f({{passo}} * k),
  "Media in {{zA}}{{ub}}" = f(pesata("{{zA}}")),
  "Media in {{zB}}{{ub}}" = f(pesata("{{zB}}")),
  "Differenza {{zA}} meno {{zB}}{{ub}}" = f(pesata("{{zA}}") - pesata("{{zB}}")),
  "Limite inferiore al 95%" = f(ci[1]),
  "Limite superiore al 95%" = f(ci[2]),
  "Blocchi del bootstrap" = nb,
  "Media pesata per l’area{{ub}}" = f(sum(tab$v * tab$area) / sum(tab$area)),
  "Media semplice delle celle{{ub}}" = f(mean(tab$v)),
  "Area oltre {{soglia_testo}} [%]" = f(100 * sum(tab$area[tab$v > {{soglia}}]) / sum(tab$area))
)
data <- data.frame(x = tab$x, y = tab$y, zona = tab$zona, area = tab$area, valore = signif(tab$v, 4))

# Carta della grandezza derivata con i confini fra le zone, tracciati fra celle vicine di zona diversa;
# distribuzione per zona pesata con l'area; distribuzione bootstrap della differenza fra le due zone.
hx <- if (ncol(V) > 1) abs(x_k[1, 2] - x_k[1, 1]) else 1
hy <- if (nrow(V) > 1) abs(y_k[2, 1] - y_k[1, 1]) else 1
lato <- which(zona_k[, -ncol(V), drop = FALSE] != zona_k[, -1, drop = FALSE], arr.ind = TRUE)
sotto <- which(zona_k[-nrow(V), , drop = FALSE] != zona_k[-1, , drop = FALSE], arr.ind = TRUE)
bordi <- rbind(
  data.frame(x = x_k[lato] + hx / 2, xend = x_k[lato] + hx / 2,
             y = y_k[lato] - hy / 2, yend = y_k[lato] + hy / 2),
  data.frame(x = x_k[sotto] - hx / 2, xend = x_k[sotto] + hx / 2,
             y = y_k[sotto] - hy / 2, yend = y_k[sotto] - hy / 2))
g1 <- ggplot(tab, aes(x, y, fill = v)) + geom_raster() +
  geom_segment(data = bordi, aes(x = x, y = y, xend = xend, yend = yend), colour = "white", linewidth = 0.5,
               inherit.aes = FALSE) +
  scale_fill_gradientn(colours = c("#153F56", "#298C9C", "#B8CDB2", "#F1D889", "#AD542F"), name = NULL) +
  labs(title = "{{titolo1}}",
       subtitle = paste0("Cella di ", {{passo}} * k, "{{ul_testo}} · ",
                         if (p$ordine == "deriva") "derivata poi aggregata" else "aggregata poi derivata"),
       x = "{{xlab}}", y = "{{ylab}}") +
  theme(legend.position = "right", legend.key.height = unit(1.4, "cm"))
g2 <- ggplot(tab, aes(v, colour = zona, weight = area / ave(area, zona, FUN = sum))) +
  geom_density(linewidth = 1, bw = 1.2 * bw.nrd0(tab$v)) + scale_colour_manual(values = col_geo) +
  labs(title = "Distribuzione per zona", subtitle = "Densità pesata con l’area delle celle",
       x = "{{vlab}}", y = "Densità")
g3 <- ggplot(data.frame(d = boot), aes(d)) + geom_histogram(bins = 30, fill = col_geo[1], colour = "#F5F6F3") +
  geom_vline(xintercept = ci, colour = col_geo[2], linetype = "dashed") +
  labs(title = "Bootstrap della differenza fra le zone",
       subtitle = paste("Blocchi di", p$blocco, "×", p$blocco, "celle ·", nb, "blocchi"),
       x = "{{zA}} meno {{zB}}{{ub}}", y = "Repliche")
plots <- list(g1, g2, g3)
"""

SLOPE = """  Q <- base$quota
  gx <- gy <- matrix(NA, nrow(Q), ncol(Q))
  gx[, 2:(ncol(Q) - 1)] <- (Q[, 3:ncol(Q)] - Q[, 1:(ncol(Q) - 2)]) / (2 * passo)
  gy[2:(nrow(Q) - 1), ] <- (Q[1:(nrow(Q) - 2), ] - Q[3:nrow(Q), ]) / (2 * passo)
  atan(sqrt(gx^2 + gy^2)) * 180 / pi"""
INDEX = """  den <- base$metano + base$continuo
  ifelse(den > 0.05, (base$metano - base$continuo) / den, NA)"""
DEM = dict(oggetti='Modello digitale del terreno', colonne='"quota"', derivata=SLOPE, ul='m', ul_testo=' m', ub=' [°]', u_testo=', in gradi',
           deriva_commento='Pendenza in gradi dalle differenze centrate della quota; le celle del margine restano senza valore.',
           xlab='Est [m]', ylab='Nord [m]', vlab='Pendenza [°]')

MODULE = dict(
    id='M12',
    prerequisites=['M11', 'M12'],
    preparation='Matrici e indici di riga e colonna, differenze finite, medie pesate, bootstrap.',
    formula=r'\begin{gathered}\bar v_Z=\dfrac{\sum_{i\in Z}a_i\,v_i}{\sum_{i\in Z}a_i}\\ \theta=\arctan\sqrt{\left(\dfrac{\partial z}{\partial x}\right)^{2}+\left(\dfrac{\partial z}{\partial y}\right)^{2}},\qquad N=\dfrac{B_1-B_2}{B_1+B_2}\end{gathered}',
    formulaExplanation='La media di una zona Z pesa ogni cella con la sua area a_i. La pendenza θ deriva dal gradiente della quota, stimato con differenze centrate; l’indice normalizzato N confronta due bande B₁ e B₂ sulla stessa cella. Pendenza e indice sono funzioni non lineari dei valori delle celle: calcolarli prima o dopo l’aggregazione a celle più grandi produce in generale risultati diversi.',
    controls=[
        dict(key='fattore', type='number', label='Fattore di aggregazione, in celle per lato', value=1, min=1, max=4, step=1),
        dict(key='ordine', type='select', label='Ordine delle operazioni', value='deriva',
             options=[dict(value='deriva', label='Derivare alla risoluzione originale, poi aggregare'),
                      dict(value='aggrega', label='Aggregare la griglia, poi derivare')]),
        dict(key='blocco', type='number', label='Lato dei blocchi del bootstrap, in celle', value=1, min=1, max=10, step=1),
    ],
    code=CODE,
    limitations=[
        'Le grandezze derivate dipendono dalla risoluzione: valori calcolati con passi diversi descrivono la superficie a scale diverse.',
        'Il bootstrap a blocchi presuppone che celle di blocchi diversi siano circa indipendenti; blocchi più piccoli della scala della dipendenza producono intervalli troppo stretti.',
    ],
    sources=[
        dict(label='Zhang e Montgomery 1994 · Dimensione delle celle dei modelli del terreno, WRR 30', url='https://doi.org/10.1029/93WR03553'),
        dict(label='Künsch 1989 · Bootstrap per osservazioni stazionarie dipendenti, Annals of Statistics 17', url='https://doi.org/10.1214/aos/1176347265'),
    ],
    reading='Con celle di [[Lato della cella [{{ul}}]]]{{ul_testo}} l’analisi usa [[Celle analizzate]] celle. La media pesata per l’area vale [[Media in {{zA}}{{ub}}]] in {{zA}} e [[Media in {{zB}}{{ub}}]] in {{zB}}{{u_testo}}; la differenza, [[Differenza {{zA}} meno {{zB}}{{ub}}]], ha intervallo bootstrap al 95% da [[Limite inferiore al 95%]] a [[Limite superiore al 95%]], con [[Blocchi del bootstrap]] blocchi di [[p.blocco]] celle di lato. Su tutta l’area la media pesata vale [[Media pesata per l’area{{ub}}]] e la media semplice delle celle [[Media semplice delle celle{{ub}}]]; l’area oltre {{soglia_testo}} è il [[Area oltre {{soglia_testo}} [%]]]% del totale.',
    variants=[],
    seed_help='Il seme determina le 999 repliche del bootstrap; medie e differenze osservate non dipendono dal seme.',
    guide=dict(
        introduction='Un raster è una griglia di celle con valori, posizione e area. La soluzione ricava una grandezza derivata, sceglie se calcolarla prima o dopo l’aggregazione a celle più grandi, la riassume per zona con medie pesate per l’area e stima l’incertezza della differenza fra due zone con un bootstrap che ricampiona blocchi di celle vicine.',
        hints=[
            'La media delle pendenze di quattro celle coincide con la pendenza calcolata sulla media delle loro quote?',
            'Diecimila celle di un raster equivalgono a diecimila osservazioni indipendenti?',
            'In una griglia in latitudine e longitudine, una cella vicina al polo copre la stessa area di una cella all’equatore?',
        ],
        stages=[
            dict(title='Ricostruire le matrici della griglia', blocks=[0],
                 explanation='Il codice ordina le celle per riga e colonna, verifica che la griglia sia completa e senza valori mancanti e costruisce con matrix le matrici delle grandezze, dell’area e della zona. byrow = TRUE rispetta l’ordine di scrittura della tabella, una riga della griglia dopo l’altra.',
                 observe='La griglia iniziale contiene [[v0|Celle analizzate]] celle con un valore derivato.'),
            dict(title='Definire la grandezza derivata', blocks=[1],
                 explanation='La funzione deriva calcola {{deriva_spiegazione}} Il passo della griglia entra nel calcolo, per cui una griglia aggregata richiede il passo moltiplicato per il fattore di aggregazione.',
                 observe='{{deriva_osserva}}'),
            dict(title='Aggregare la griglia', blocks=[2],
                 explanation='blocco raggruppa le celle in quadrati di k × k e ne calcola la media pesata con l’area, ignorando i valori mancanti; l’area dei blocchi è la somma delle aree e la zona è quella più frequente. Con l’ordine deriva la grandezza derivata viene calcolata alla risoluzione originale e poi mediata; con l’ordine aggrega vengono mediate le grandezze di base e la derivata si calcola sulla griglia aggregata.',
                 observe='Con fattore 1 i due ordini coincidono e la cella conserva il lato originale, [[v0|Lato della cella [{{ul}}]]]{{ul_testo}}.'),
            dict(title='Riassumere per zona e stimare l’incertezza', blocks=[3],
                 explanation='Il codice raccoglie le celle con un valore in una tabella, assegna ogni cella a un blocco di p$blocco × p$blocco celle e precalcola per ogni blocco le somme pesate di ciascuna zona. Ogni replica del bootstrap estrae i blocchi con reinserimento e ricalcola la differenza fra le medie pesate delle due zone; i quantili 2,5% e 97,5% delle 999 repliche danno l’intervallo.',
                 observe='Con blocchi di una cella la differenza ha intervallo da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]].'),
            dict(title='Rappresentare carta, distribuzioni e bootstrap', blocks=[4],
                 explanation='Il primo grafico riporta la grandezza derivata sulla griglia analizzata e traccia i confini fra celle vicine di zona diversa. Il secondo confronta le distribuzioni delle zone con densità pesate dall’area. Il terzo mostra le repliche bootstrap della differenza con i limiti dell’intervallo al 95%.',
                 observe='Le distribuzioni delle zone si sovrappongono in parte, e l’istogramma del bootstrap si centra sulla differenza osservata.'),
        ],
        interpretation=[],
        alternatives=[
            'Il pacchetto terra gestisce raster e proiezioni e calcola pendenza ed esposizione con l’algoritmo di Horn, che usa le otto celle vicine.',
            'Un modello di regressione con errori spazialmente correlati confronta le zone stimando esplicitamente la dipendenza fra le celle.',
            'Il lato dei blocchi del bootstrap si può scegliere dal range del semivariogramma della grandezza derivata, come nel capitolo M11.',
        ],
        pitfalls=[
            'Confrontare grandezze derivate da griglie con passi diversi attribuisce alla superficie una differenza dovuta alla risoluzione.',
            'Il bootstrap cella per cella tratta come indipendenti celle correlate e restringe l’intervallo della differenza fra zone.',
            'La media semplice delle celle di una griglia geografica attribuisce alle alte latitudini un peso maggiore della loro area.',
        ],
    ),
)

WORLDS = {
    'M12-b': dict(
        planet='Aeria b', family='rocky', seed=12021,
        title='Pendenze dei versanti su granito e scisti di Aeria b',
        question='I versanti impostati sul granito di Aeria b sono più ripidi di quelli sugli scisti, e quanto è certa la differenza tenendo conto della dipendenza fra celle vicine?',
        narrative=[
            'L’altopiano di Aeria b è attraversato da un contatto fra scisti fratturati, a ovest, e un granito massiccio, a est. Sulla Terra K. M. Schmidt e D. R. Montgomery mostrarono che la resistenza dell’ammasso roccioso, alla scala del rilievo, limita altezza e pendenza dei versanti, e B. A. Clarke e D. W. Burbank trovarono in due catene montuose pendenze modali vicine a 32°, con la maggior parte delle frane innescate su versanti più ripidi.',
            'Il modello digitale sintetico ha 96 × 96 celle di 30 m. Nel generatore la quota è un campo gaussiano lisciato con la stessa lunghezza di correlazione nelle due unità e un’ampiezza doppia sul granito, per cui i versanti del granito risultano più ripidi.',
            'La differenza fra le pendenze medie delle due unità si stima su migliaia di celle, ma celle vicine appartengono allo stesso versante. L’indagine confronta l’intervallo bootstrap cella per cella con quello a blocchi e verifica come la risoluzione modifica le pendenze.',
        ],
        steps=[
            'Confronta le pendenze medie del granito e degli scisti e la quota dell’area oltre 35°.',
            'Confronta l’intervallo bootstrap con blocchi di 1 e di 10 celle.',
            'Aggrega a celle di 120 m nei due ordini e confronta le pendenze medie.',
        ],
        limitations=['Modello sintetico: la quota è un campo lisciato privo di una rete di drenaggio, mentre i versanti reali si organizzano attorno ai corsi d’acqua.'],
        sources=[
            dict(label='Schmidt e Montgomery 1995 · Limits to relief, Science 270', url='https://doi.org/10.1126/science.270.5236.617'),
            dict(label='Clarke e Burbank 2010 · Fratturazione e versanti al limite di stabilità, EPSL', url='https://doi.org/10.1016/j.epsl.2010.07.011'),
        ],
        names=dict(DEM, passo='30', zA='granito', zB='scisti', soglia='35', soglia_testo='35°', titolo1='Pendenza dei versanti',
                   deriva_spiegazione='le derivate della quota lungo le colonne e lungo le righe con differenze centrate, divise per due passi, e trasforma la norma del gradiente in un angolo in gradi; le celle del margine, prive di uno dei due vicini, restano senza valore.',
                   deriva_osserva='Alla risoluzione di 30 m la pendenza media vale [[v0|Media pesata per l’area [°]]]° su tutta l’area.'),
        variants=[dict(blocco=10), dict(fattore=4), dict(fattore=4, ordine='aggrega')],
        observe={'4': 'La carta mostra pendenze più alte a est del contatto, segnato dalla linea bianca; la distribuzione del granito è spostata verso valori maggiori, e con blocchi di una cella l’istogramma bootstrap è stretto attorno alla differenza osservata.'},
        interpretation=[
            'Alla risoluzione di 30 m la pendenza media vale [[v0|Media in granito [°]]]° sul granito e [[v0|Media in scisti [°]]]° sugli scisti; il [[v0|Area oltre 35° [%]]]% dell’area supera 35°, oltre la pendenza modale di circa 32° al di sopra della quale Clarke e Burbank osservarono l’innesco della maggior parte delle frane. Il bootstrap cella per cella dà per la differenza un intervallo da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]]°; con blocchi di 10 celle, cioè 300 m di lato, l’intervallo si allarga da [[v1|Limite inferiore al 95%]] a [[v1|Limite superiore al 95%]]°, perché i versanti si estendono su centinaia di metri e le celle contengono molta meno informazione indipendente del loro numero.',
            'Con celle di 120 m la media delle pendenze calcolate a 30 m resta [[v2|Media in granito [°]]]° sul granito, mentre la pendenza calcolata sulle quote aggregate scende a [[v3|Media in granito [°]]]°, e l’area oltre 35° passa dal [[v0|Area oltre 35° [%]]]% al [[v3|Area oltre 35° [%]]]%. La pendenza dipende dal passo a cui si calcola, come mostrarono W. Zhang e D. R. Montgomery confrontando modelli del terreno con celle di dimensioni diverse.',
        ],
        gen=dict(tipo='dem', nr=96, nc=96, passo=30, livello=1200, pendenza_reg=0, bordo=48, zone=['scisti', 'granito'],
                 A=[60, 120], L=[6, 6], rialzo=0),
        columns=dict(riga='riga della griglia, da nord', colonna='colonna della griglia, da ovest', x='coordinata est del centro, m',
                     y='coordinata nord del centro, m', zona='unità geologica', area='area della cella, m²', quota='quota, m'),
        dataset='Modello digitale sintetico di 96 × 96 celle di 30 m su due unità geologiche',
        processing=['Quota = 1200 m + campo gaussiano lisciato con nucleo di 6 celle, di deviazione standard 60 m sugli scisti e 120 m sul granito.',
                    'Passaggio graduale fra le due unità attorno alla colonna 48.'],
        limits=['Nessuna rete di drenaggio, nessun errore di quota.'],
    ),
    'M12-e': dict(
        planet='Aeria e', family='acid', seed=12051,
        title='Tessera e pianure di Aeria e: pendenze e risoluzione del modello del terreno',
        question='La differenza di pendenza fra la tessera e le pianure di Aeria e resta visibile quando il modello del terreno ha celle di 800 m o di 1,6 km?',
        narrative=[
            'Sotto le nubi acide di Aeria e, come su Venere, gli altipiani di tessera sono terreni deformati da creste e solchi incrociati, più chiari al radar e più accidentati delle pianure laviche che li circondano. Su Venere l’altopiano di Alpha Regio, una tessera di circa 1300 × 1500 km, si eleva in media di circa 1 km sulle pianure circostanti.',
            'Il modello digitale sintetico copre 19,2 km di lato con celle di 200 m. Nel generatore la tessera è un disco rialzato di 900 m con rilievi di deviazione standard 150 m su lunghezze di poche celle, mentre le pianure hanno ondulazioni di 40 m su lunghezze di alcuni chilometri.',
            'Le pendenze ricavate da un modello del terreno dipendono dalla dimensione delle celle: Q. Wu e colleghi osservarono che le pendenze diminuiscono con regolarità quando il modello viene aggregato a celle più grandi. L’indagine confronta tessera e pianure con celle da 200 m a 1,6 km.',
        ],
        steps=[
            'Confronta le pendenze medie della tessera e delle pianure con celle di 200 m.',
            'Aggrega a celle di 800 m nei due ordini e confronta i risultati.',
            'Ripeti con celle di 1,6 km, aggregando le quote, e osserva l’intervallo della differenza.',
        ],
        limitations=['Modello sintetico: la tessera è un disco isotropo, mentre le tessere reali hanno creste e solchi orientati secondo le direzioni della deformazione.'],
        sources=[
            dict(label='The Planetary Society · Tessera terrain on Venus', url='https://www.planetary.org/articles/02071317-venus-tessera'),
            dict(label='NASA NTRS · Deformazione delle pianure ai margini di Alpha Regio', url='https://ntrs.nasa.gov/api/citations/19930005128/downloads/19930005128.pdf'),
            dict(label='Wu, Li e Huang 2008 · Attributi topografici e risoluzione dei modelli del terreno', url='https://uwaterloo.ca/geospatial-intelligence/sites/default/files/uploads/files/a_study_on_dem-derived_primary_topographic_attributes_for_hydrologic_applications_sensitivity_to_elevation_data_resolution.pdf'),
        ],
        names=dict(DEM, passo='200', zA='tessera', zB='pianure', soglia='10', soglia_testo='10°', titolo1='Pendenza fra tessera e pianure',
                   deriva_spiegazione='le derivate della quota lungo le colonne e lungo le righe con differenze centrate, divise per due passi, e trasforma la norma del gradiente in un angolo in gradi; le celle del margine, prive di uno dei due vicini, restano senza valore.',
                   deriva_osserva='Con celle di 200 m la pendenza media vale [[v0|Media pesata per l’area [°]]]° su tutta l’area.'),
        control_values=dict(fattore=dict(max=8)),
        variants=[dict(fattore=4, ordine='aggrega'), dict(fattore=4), dict(fattore=8, ordine='aggrega'), dict(blocco=5)],
        observe={'4': 'La carta mostra il disco della tessera con pendenze elevate e un anello ripido sul margine del rialzo; la distribuzione delle pianure si concentra sotto 5°, quella della tessera si estende oltre 30°.'},
        interpretation=[
            'Con celle di 200 m la tessera ha pendenza media [[v0|Media in tessera [°]]]° e le pianure [[v0|Media in pianure [°]]]°, con una differenza di [[v0|Differenza tessera meno pianure [°]]]°; con blocchi di 5 celle l’intervallo bootstrap va da [[v4|Limite inferiore al 95%]] a [[v4|Limite superiore al 95%]]°. Aggregando le quote a celle di 800 m la pendenza della tessera scende a [[v1|Media in tessera [°]]]°, mentre la media delle pendenze calcolate a 200 m resta [[v2|Media in tessera [°]]]°: le creste della tessera, larghe poche centinaia di metri, scompaiono dentro le celle aggregate.',
            'Con celle di 1,6 km la differenza si riduce a [[v3|Differenza tessera meno pianure [°]]]°, con intervallo bootstrap da [[v3|Limite inferiore al 95%]] a [[v3|Limite superiore al 95%]]°, e le pianure appaiono più ripide, [[v3|Media in pianure [°]]]°, perché le loro celle comprendono il bordo del rialzo. Un modello del terreno con celle più grandi delle forme della tessera la rende indistinguibile dalle pianure.',
        ],
        gen=dict(tipo='dem', nr=96, nc=96, passo=200, livello=0, pendenza_reg=0, raggio=27, zone=['pianure', 'tessera'],
                 A=[40, 150], L=[12, 2.5], rialzo=900),
        columns=dict(riga='riga della griglia, da nord', colonna='colonna della griglia, da ovest', x='coordinata est del centro, m',
                     y='coordinata nord del centro, m', zona='unità morfologica', area='area della cella, m²', quota='quota relativa, m'),
        dataset='Modello digitale sintetico di 96 × 96 celle di 200 m con una tessera circondata da pianure',
        processing=['Pianure: campo gaussiano lisciato con nucleo di 12 celle e deviazione standard 40 m.',
                    'Tessera: disco di raggio 27 celle rialzato di 900 m, con campo lisciato su 2,5 celle e deviazione standard 150 m; passaggio graduale al bordo.'],
        limits=['Tessera isotropa, nessun cratere, nessun errore di quota.'],
    ),
    'M12-f': dict(
        planet='Aeria f', family='gas', seed=12061,
        title='Nubi alte e foschia polare di Aeria f nella banda del metano',
        question='L’indice fra banda del metano e continuo distingue le zone chiare dalle bande scure di Aeria f, e quanto cambia la media globale pesando le celle con la loro area?',
        narrative=[
            'Il gigante gassoso Aeria f mostra, come Giove, zone chiare e bande scure alternate in latitudine. Nella banda del metano a 890 nm il gas assorbe gran parte della luce, e le immagini vedono soltanto nubi e foschie alte; nelle immagini di Cassini ottenute dividendo la banda del metano per una lunghezza d’onda vicina, la foschia stratosferica polare di Giove appare brillante.',
            'Il campione sintetico è una griglia di 3° in latitudine e longitudine fra 78° nord e 78° sud. Nel generatore le zone chiare riflettono di più sia nel continuo sia nella banda del metano, perché le loro nubi sono più alte, e oltre 60° di latitudine una foschia polare aumenta la riflettanza nel metano.',
            'In una griglia geografica le celle hanno la stessa ampiezza in gradi e un’area proporzionale al coseno della latitudine: una cella a 75° copre circa un quarto dell’area di una cella equatoriale. L’indagine confronta le medie con e senza pesi d’area e l’effetto dell’aggregazione su fasce larghe 12°.',
        ],
        steps=[
            'Confronta l’indice medio delle zone chiare e delle bande scure.',
            'Confronta la media pesata per l’area con la media semplice delle celle.',
            'Aggrega a celle di 9° nei due ordini e osserva la differenza fra zone e bande.',
        ],
        limitations=['Immagini sintetiche: nessuna geometria di osservazione, nessun oscuramento al bordo e nessuna tempesta isolata.'],
        sources=[dict(label='NASA Photojournal · PIA02865, Jupiter clouds in depth', url='https://photojournal.jpl.nasa.gov/catalog/PIA02865')],
        names=dict(oggetti='Immagini nel continuo e nella banda del metano', colonne='"metano", "continuo"', derivata=INDEX,
                   deriva_commento='Indice normalizzato fra banda del metano e continuo; con un denominatore minore di 0,05 la cella resta senza valore.',
                   deriva_spiegazione='l’indice normalizzato fra la riflettanza nella banda del metano e quella nel continuo, che vale −1 quando il metano assorbe tutta la luce e 0 quando le due bande coincidono; un denominatore minore di 0,05 renderebbe l’indice instabile e lascia la cella senza valore.',
                   deriva_osserva='L’indice medio pesato per l’area vale [[v0|Media pesata per l’area]].',
                   passo='3', ul='°', ul_testo='°', ub='', u_testo='', zA='zona chiara', zB='banda scura', soglia='-0.7', soglia_testo='−0,7',
                   titolo1='Indice del metano', xlab='Longitudine [°]', ylab='Latitudine [°]', vlab='Indice normalizzato'),
        variants=[dict(blocco=5), dict(fattore=3, ordine='aggrega'), dict(fattore=3)],
        observe={'4': 'Nella carta le fasce alternate appaiono come strisce orizzontali e le due calotte oltre 60° hanno l’indice più alto; la distribuzione della regione polare è separata da quelle di zone e bande, che si sovrappongono in parte.'},
        interpretation=[
            'L’indice medio vale [[v0|Media in zona chiara]] nelle zone chiare e [[v0|Media in banda scura]] nelle bande scure: la differenza, [[v0|Differenza zona chiara meno banda scura]], è piccola rispetto alla variabilità entro ciascuna fascia, e con blocchi di 15° l’intervallo bootstrap va da [[v1|Limite inferiore al 95%]] a [[v1|Limite superiore al 95%]]. La regione polare, con l’indice più alto per la foschia, pesa sul risultato globale: la media semplice delle celle vale [[v0|Media semplice delle celle]] e quella pesata per l’area [[v0|Media pesata per l’area]], perché la griglia contiene tante celle per grado di latitudine vicino ai poli quante all’equatore, con un’area minore.',
            'Con celle di 9° la differenza fra zone e bande scende a [[v2|Differenza zona chiara meno banda scura]] aggregando le riflettanze e a [[v3|Differenza zona chiara meno banda scura]] aggregando l’indice: celle larghe quasi quanto le fasce mescolano zone e bande, e la loro appartenenza viene decisa dalla maggioranza delle celle originali.',
        ],
        gen=dict(tipo='bande', lat_max=78, passo=3, periodo=24, polo=60, zone=['zona chiara', 'banda scura', 'regione polare'],
                 cont=[0.45, 0.2], met=[0.05, 0.04, 0.08]),
        columns=dict(riga='riga della griglia, da nord', colonna='colonna della griglia, da longitudine 0', x='longitudine del centro, gradi',
                     y='latitudine del centro, gradi', zona='fascia atmosferica', area='area relativa della cella, coseno della latitudine',
                     continuo='riflettanza nel continuo', metano='riflettanza nella banda del metano'),
        dataset='Griglia sintetica di 53 × 120 celle di 3° con due bande spettrali',
        processing=['Zone chiare dove il seno di 2π latitudine/24° è positivo; regione polare oltre 60°.',
                    'Continuo = 0,45 + 0,2 nelle zone chiare; metano = 0,05 + 0,04 nelle zone chiare + 0,08 nella regione polare; a ciascuna banda si somma un campo lisciato su 2 celle.'],
        limits=['Nessuna geometria di osservazione e nessuna variazione in longitudine oltre al rumore lisciato.'],
    ),
}
