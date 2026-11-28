# M14 · Estremi: massimi annuali con Gumbel o GEV, livelli di ritorno, bootstrap parametrico e probabilità di superamento.
CODE = r"""# {{serie}}: un massimo per anno. L'analisi usa gli ultimi p$anni anni disponibili.
d <- observations[order(observations$anno), ]
d <- tail(d, p$anni)
x <- d$massimo
n <- length(x)
stopifnot(n >= 10, !anyNA(x))

# Log-verosimiglianza negativa della GEV, con forma xi; per xi = 0 coincide con quella della Gumbel.
# La stima parte dai momenti della Gumbel e cerca il minimo con optim.
nll <- function(q, x) {
  mu <- q[1]; s <- exp(q[2]); xi <- q[3]; z <- (x - mu) / s
  if (abs(xi) > 1) return(1e10)
  if (abs(xi) < 1e-8) return(length(x) * log(s) + sum(z) + sum(exp(-z)))
  t <- 1 + xi * z
  if (any(t <= 0)) return(1e10)
  length(x) * log(s) + (1 + 1 / xi) * sum(log(t)) + sum(t^(-1 / xi))
}
stima <- function(x, modello) {
  s0 <- sqrt(6) * sd(x) / pi
  m0 <- mean(x) - 0.5772 * s0
  if (modello == "gumbel") {
    o <- optim(c(m0, log(s0)), function(q) nll(c(q, 0), x))
    return(c(o$par[1], exp(o$par[2]), 0, o$value))
  }
  o <- optim(c(m0, log(s0), 0.05), nll, x = x, control = list(maxit = 2000))
  c(o$par[1], exp(o$par[2]), o$par[3], o$value)
}
livello <- function(q, T) {
  y <- -log(1 - 1 / T)
  if (abs(q[3]) < 1e-8) q[1] - q[2] * log(y) else q[1] - q[2] / q[3] * (1 - y^(-q[3]))
}
simula <- function(q, n) {
  y <- -log(runif(n))
  if (abs(q[3]) < 1e-8) q[1] - q[2] * log(y) else q[1] + q[2] / q[3] * (y^(-q[3]) - 1)
}

# Stima del modello scelto e confronto delle due stime con l'AIC; bootstrap parametrico: 300 serie della
# stessa lunghezza simulate dal modello stimato, ristimate, danno l'intervallo dei livelli di ritorno.
q <- stima(x, p$modello)
gum <- stima(x, "gumbel")
gev <- stima(x, "gev")
periodi <- exp(seq(log(1.1), log(max(1000, p$tempo)), length.out = 40))
boot <- t(replicate(300, {
  qb <- stima(simula(q, n), p$modello)
  sapply(c(p$tempo, periodi), livello, q = qb)
}))
ci <- quantile(boot[, 1], c(0.025, 0.975), names = FALSE)
ripartizione <- function(v) {
  z <- (v - q[1]) / q[2]
  if (abs(q[3]) < 1e-8) return(exp(-exp(-z)))
  t <- 1 + q[3] * z
  if (t <= 0) return(if (q[3] < 0) 1 else 0)
  exp(-t^(-1 / q[3]))
}
Fmax <- ripartizione(max(x))
metrics <- metric(
  "Anni analizzati" = n,
  "Posizione{{ub}}" = f(q[1]),
  "Scala{{ub}}" = f(q[2]),
  "Forma" = f(q[3], 2),
  "AIC del GEV meno AIC della Gumbel" = f(2 * (gev[4] + 3) - 2 * (gum[4] + 2), 2),
  "Livello di ritorno{{ub}}" = f(livello(q, p$tempo)),
  "Limite inferiore al 95%{{ub}}" = f(ci[1]),
  "Limite superiore al 95%{{ub}}" = f(ci[2]),
  "Massimo osservato{{ub}}" = f(max(x)),
  "Tempo di ritorno del massimo osservato [anni]" =
    if (Fmax < 1) f(1 / (1 - Fmax)) else "oltre il limite superiore",
  "Limite superiore della distribuzione{{ub}}" = if (q[3] < 0) f(q[1] - q[2] / q[3]) else "assente",
  "Probabilità di almeno un superamento in {{orizzonte}} anni [%]" =
    f(100 * (1 - (1 - 1 / p$tempo)^{{orizzonte}}))
)
data <- data.frame(anno = d$anno, massimo = x, rango = rank(-x, ties.method = "first"),
                   periodo_empirico = round((n + 1) / rank(-x, ties.method = "first"), 2))

# Livelli di ritorno stimati con la banda bootstrap e i massimi osservati in posizione di Weibull;
# serie dei massimi annuali; quantili del modello contro valori osservati.
curva <- data.frame(T = periodi, z = sapply(periodi, livello, q = q),
                    basso = apply(boot[, -1], 2, quantile, 0.025),
                    alto = apply(boot[, -1], 2, quantile, 0.975))
g1 <- ggplot(curva, aes(T)) +
  geom_ribbon(aes(ymin = basso, ymax = alto), fill = col_geo[1], alpha = 0.2) +
  geom_line(aes(y = z), colour = col_geo[1], linewidth = 1) +
  geom_point(data = data, aes(periodo_empirico, massimo), colour = col_geo[2], size = 1.8) +
  geom_vline(xintercept = p$tempo, linetype = "dashed", colour = "grey45") +
  scale_x_log10() +
  labs(title = "{{titolo1}}",
       subtitle = paste("Modello", p$modello, "· banda bootstrap al 95% · punti: massimi osservati"),
       x = "Tempo di ritorno [anni]", y = "{{ylab}}")
g2 <- ggplot(d, aes(anno, massimo)) +
  geom_segment(aes(xend = anno, yend = min(massimo)), colour = "grey70") +
  geom_point(colour = col_geo[1], size = 1.8) +
  geom_hline(yintercept = livello(q, p$tempo), colour = col_geo[2], linetype = "dashed") +
  labs(title = "Massimi annuali", subtitle = paste("Tratteggio: livello di ritorno a", p$tempo, "anni"),
       x = "Anno", y = "{{ylab}}")
qq <- data.frame(teorico = sapply(seq_len(n) / (n + 1), function(pr) livello(q, 1 / (1 - pr))),
                 osservato = sort(x))
g3 <- ggplot(qq, aes(teorico, osservato)) + geom_abline(slope = 1, intercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2) +
  labs(title = "Quantili del modello e osservati", subtitle = paste("Modello", p$modello),
       x = "Quantile del modello", y = "Valore osservato")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M14',
    prerequisites=['M05', 'M14'],
    preparation='Funzione di ripartizione e quantili, massima verosimiglianza con optim, bootstrap parametrico, criterio AIC.',
    formula=r'\begin{gathered}G(z)=\exp\!\left\{-\left[1+\xi\,\dfrac{z-\mu}{\sigma}\right]^{-1/\xi}\right\},\qquad \xi\to0:\ G(z)=\exp\!\left[-e^{-(z-\mu)/\sigma}\right]\\ z_T=\mu-\dfrac{\sigma}{\xi}\left[1-\left(-\ln\!\left(1-\tfrac{1}{T}\right)\right)^{-\xi}\right],\qquad P_L=1-\left(1-\tfrac{1}{T}\right)^{L}\end{gathered}',
    formulaExplanation='G è la funzione di ripartizione del massimo annuale secondo la distribuzione generalizzata dei valori estremi (GEV), con posizione μ, scala σ e forma ξ; quando ξ tende a zero si ottiene la Gumbel. Il livello di ritorno z_T è il valore superato con probabilità 1/T in ciascun anno, cioè in media una volta ogni T anni. P_L è la probabilità che z_T venga superato almeno una volta in L anni indipendenti. Con ξ negativa la distribuzione ha il limite superiore μ − σ/ξ; con ξ positiva la coda decresce come una potenza.',
    controls=[
        dict(key='modello', type='select', label='Modello dei massimi annuali', value='gumbel',
             options=[dict(value='gumbel', label='Gumbel, forma nulla'),
                      dict(value='gev', label='Distribuzione generalizzata dei valori estremi (GEV)')]),
        dict(key='tempo', type='number', label='Tempo di ritorno [anni]', value=100, min=2, max=1000, step=1),
        dict(key='anni', type='number', label='Anni analizzati, a partire dal più recente', value=30, min=15, max=30, step=1),
    ],
    code=CODE,
    limitations=[
        'Il modello tratta i massimi annuali come indipendenti e identicamente distribuiti: una tendenza o un cambiamento della strumentazione rende il livello di ritorno una quantità variabile nel tempo.',
        'Il bootstrap parametrico simula dalla distribuzione stimata e ignora l’incertezza sulla scelta del modello; se la forma stimata è lontana da quella vera, l’intervallo può escludere il livello vero.',
        'Un solo valore per anno scarta gli altri eventi intensi dello stesso anno, che i modelli a soglia usano.',
    ],
    sources=[
        dict(label='Coles 2001 · An Introduction to Statistical Modeling of Extreme Values, Springer', url='https://doi.org/10.1007/978-1-4471-3675-0'),
    ],
    reading='Con [[Anni analizzati]] massimi annuali e il modello [[p.modello]] la forma vale [[Forma]] e il livello di ritorno a [[p.tempo]] anni è [[Livello di ritorno{{ub}}]]{{u}}, con intervallo bootstrap al 95% da [[Limite inferiore al 95%{{ub}}]] a [[Limite superiore al 95%{{ub}}]]{{u}}. Il massimo osservato, [[Massimo osservato{{ub}}]]{{u}}, ha secondo il modello un tempo di ritorno, in anni, pari a [[Tempo di ritorno del massimo osservato [anni]]]. La differenza di AIC fra GEV e Gumbel vale [[AIC del GEV meno AIC della Gumbel]], e la probabilità di almeno un superamento del livello in {{orizzonte}} anni è [[Probabilità di almeno un superamento in {{orizzonte}} anni [%]]]%.',
    variants=[],
    seed_help='Il seme determina le 300 serie simulate del bootstrap parametrico.',
    guide=dict(
        introduction='Un massimo annuale riassume l’evento più intenso di ogni anno. La soluzione adatta ai massimi una Gumbel o una distribuzione generalizzata dei valori estremi, ricava il livello di ritorno per il tempo scelto con un intervallo bootstrap, valuta quanto il modello considera raro il massimo osservato e traduce il tempo di ritorno nella probabilità di almeno un superamento entro un orizzonte di progetto.',
        hints=[
            'Un livello con tempo di ritorno di 100 anni può essere superato due volte nello stesso decennio?',
            'Che cosa accade ai livelli di ritorno molto lunghi se la distribuzione ha un limite superiore?',
            'Quanti anni di dati sostengono la stima di un livello superato in media una volta ogni 500 anni?',
        ],
        stages=[
            dict(title='Selezionare la serie dei massimi', blocks=[0],
                 explanation='Il codice ordina i massimi per anno, conserva gli ultimi p$anni valori e verifica che restino almeno dieci anni privi di dati mancanti.',
                 observe='Con i parametri iniziali l’analisi usa [[v0|Anni analizzati]] massimi annuali.'),
            dict(title='Scrivere verosimiglianza e livelli di ritorno', blocks=[1],
                 explanation='nll calcola la log-verosimiglianza negativa del GEV e passa alla formula della Gumbel quando la forma è nulla; i parametri che lasciano dati fuori dal supporto ricevono una penalità molto grande. stima parte dai valori della Gumbel ricavati da media e deviazione standard e minimizza nll con optim, stimando il logaritmo della scala per mantenerla positiva. livello inverte la funzione di ripartizione per il tempo di ritorno T, e simula genera massimi con il metodo dell’inversione.',
                 observe='Con il modello iniziale la posizione vale [[v0|Posizione{{ub}}]]{{u}} e la scala [[v0|Scala{{ub}}]]{{u}}.'),
            dict(title='Stimare, confrontare e propagare l’incertezza', blocks=[2],
                 explanation='Il modello scelto, la Gumbel e il GEV vengono stimati sugli stessi dati; la differenza di AIC confronta il GEV, che ha un parametro in più, con la Gumbel, e valori negativi favoriscono il GEV. Il bootstrap parametrico simula 300 serie della stessa lunghezza dal modello stimato, le ristima e conserva i livelli di ritorno, da cui i quantili al 2,5% e al 97,5%. ripartizione calcola la probabilità di non superare il massimo osservato, e il reciproco del suo complemento dà il tempo di ritorno di quel valore secondo il modello.',
                 observe='Con i parametri iniziali il livello di ritorno vale [[v0|Livello di ritorno{{ub}}]]{{u}}, fra [[v0|Limite inferiore al 95%{{ub}}]] e [[v0|Limite superiore al 95%{{ub}}]]{{u}}.'),
            dict(title='Rappresentare livelli, serie e quantili', blocks=[3],
                 explanation='Il primo grafico riporta la curva dei livelli di ritorno sulla scala logaritmica del tempo, con la banda bootstrap e i massimi osservati nella posizione di Weibull, (n + 1)/rango. Il secondo mostra la serie dei massimi con il livello di ritorno scelto. Il terzo confronta i quantili del modello con i valori ordinati: punti lontani dalla bisettrice nella parte alta indicano una coda descritta male.',
                 observe='I massimi osservati seguono la curva per i tempi di ritorno brevi, e la banda si allarga verso quelli lunghi.'),
        ],
        interpretation=[],
        alternatives=[
            'Il pacchetto extRemes stima GEV e Gumbel con la massima verosimiglianza e calcola intervalli dei livelli di ritorno anche con la verosimiglianza profilo.',
            'I modelli a soglia, con la distribuzione di Pareto generalizzata, usano tutti i valori sopra una soglia elevata e sfruttano più informazione dei massimi annuali.',
            'Se i massimi mostrano una tendenza, la posizione o la scala possono dipendere dal tempo, come nei modelli per sequenze non stazionarie descritti da Coles.',
        ],
        pitfalls=[
            'Leggere il tempo di ritorno come l’attesa garantita fra due eventi: un livello a 100 anni ha probabilità dell’1% in ogni anno, anche in quello successivo a un superamento.',
            'Estrapolare con la Gumbel a tempi di ritorno molto più lunghi della serie: la forma nulla è un’ipotesi forte sulla coda.',
            'Leggere l’intervallo bootstrap come incertezza completa: esso descrive la variabilità della stima entro il modello scelto e trascura quella sulla scelta del modello.',
        ],
    ),
)

COLS = dict(anno='anno', massimo='valore massimo dell’anno')

WORLDS = {
    'M14-e': dict(
        planet='Pyra e', family='rocky', seed=14051,
        title='La magnitudo con tempo di ritorno di 500 anni nella regione sismica di Pyra e',
        question='Quale magnitudo massima annuale viene superata in media una volta ogni 500 anni nella regione sismica di Pyra e, e quanto dipende la stima dall’ipotesi sulla coda della distribuzione?',
        narrative=[
            'Una rete sismica registra dal 1950 i terremoti di una regione di Pyra e attraversata da un sistema di faglie di lunghezza finita. La serie riporta la magnitudo più alta di ogni anno, con una cifra decimale, per 75 anni.',
            'B. Epstein e C. Lomnitz hanno descritto il numero annuo di terremoti con una variabile di Poisson e le magnitudo con una legge esponenziale, da cui segue una Gumbel per la magnitudo massima annuale. P. W. Burton ha adottato la terza distribuzione asintotica di Gumbel, dotata di un limite superiore alla magnitudo, e ha osservato che quel limite risulta spesso incerto pur essendo riconoscibile, mentre la curvatura della distribuzione emerge di solito con chiarezza.',
            'Nel generatore i massimi seguono una distribuzione generalizzata dei valori estremi con forma −0,22 e limite superiore 6,9; il livello vero a 500 anni è 6,4 e quello a 50 anni 6,1. L’indagine confronta Gumbel e GEV per un tempo di ritorno quasi sette volte più lungo della serie, e valuta quanto ciascun modello considera raro il massimo osservato, 6,2 nel 1962.',
        ],
        steps=[
            'Stima con la Gumbel il livello di ritorno a 500 anni e leggi il tempo di ritorno del massimo osservato.',
            'Passa al GEV e confronta forma, differenza di AIC e limite superiore della distribuzione.',
            'Riporta il tempo di ritorno a 50 anni e confronta i due modelli entro l’intervallo coperto dai dati.',
        ],
        limitations=['Campione sintetico: la serie è completa dal 1950, mentre i cataloghi reali hanno soglie di completezza variabili nel tempo e magnitudo calcolate con scale diverse.'],
        sources=[
            dict(label='Epstein e Lomnitz 1966 · A model for the occurrence of large earthquakes, Nature 211', url='https://doi.org/10.1038/211954b0'),
            dict(label='Burton 1979 · Rischio sismico dall’Europa meridionale all’India con la terza distribuzione di Gumbel, Geophysical Journal 59', url='https://doi.org/10.1111/j.1365-246x.1979.tb06766.x'),
        ],
        names=dict(serie='Magnitudo massima annuale', ub='', u='', orizzonte='50', titolo1='Livelli di ritorno della magnitudo', ylab='Magnitudo'),
        control_values=dict(tempo=dict(value=500), anni=dict(value=75, max=75)),
        variants=[dict(modello='gev'), dict(modello='gev', tempo=50), dict(tempo=50)],
        observe={'3': 'Con la Gumbel la curva dei livelli di ritorno cresce in modo quasi lineare nel logaritmo del tempo, mentre i massimi osservati si appiattiscono attorno a 5,6 e restano sotto la banda per i tempi di ritorno superiori a circa 10 anni; nel grafico dei quantili i valori più alti cadono sotto la bisettrice.'},
        interpretation=[
            'Con la Gumbel il livello a 500 anni vale [[v0|Livello di ritorno]], con intervallo da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]], più di un’unità di magnitudo sopra il livello vero di 6,4, che l’intervallo esclude. La Gumbel cresce senza limite con il logaritmo del tempo di ritorno, mentre i massimi osservati si appiattiscono: secondo il modello il massimo del 1962, 6,2, ha un tempo di ritorno di [[v0|Tempo di ritorno del massimo osservato [anni]]] anni, molto meno dei 76 della sua posizione empirica in una serie di 75 anni.',
            'Il GEV stima una forma di [[v1|Forma]] e un limite superiore della distribuzione a [[v1|Limite superiore della distribuzione]], e la differenza di AIC, [[v1|AIC del GEV meno AIC della Gumbel]], lo preferisce con chiarezza. Il livello a 500 anni scende a [[v1|Livello di ritorno]], fra [[v1|Limite inferiore al 95%]] e [[v1|Limite superiore al 95%]]: la forma stimata è più negativa di quella vera, −0,22, e il limite stimato cade sotto il livello vero, che anche questo intervallo esclude. I campioni del bootstrap provengono da una distribuzione che non supera mai [[v1|Limite superiore della distribuzione]], e meno del 2% delle repliche raggiunge 6,4. Il massimo del 1962, a 0,18 dal limite stimato, riceve un tempo di ritorno di [[v1|Tempo di ritorno del massimo osservato [anni]]] anni, contro i 91 del generatore.',
            'A 50 anni, entro l’intervallo coperto dai dati, il GEV stima [[v2|Livello di ritorno]] e la Gumbel [[v3|Livello di ritorno]]: la distanza fra i due modelli si riduce a meno della metà di quella a 500 anni, e i massimi osservati di 5,8 e 6,2, nelle posizioni di 38 e 76 anni, stanno più vicini al GEV. Il livello vero, 6,1, cade fra i due intervalli, da [[v2|Limite inferiore al 95%]] a [[v2|Limite superiore al 95%]] e da [[v3|Limite inferiore al 95%]] a [[v3|Limite superiore al 95%]], perché ciascun intervallo descrive l’incertezza entro il proprio modello. In 50 anni la probabilità di superare almeno una volta il livello a 500 anni è del [[v0|Probabilità di almeno un superamento in 50 anni [%]]]%, quella di superare il livello a 50 anni del [[v2|Probabilità di almeno un superamento in 50 anni [%]]]%.',
        ],
        gen=dict(inizio=1950, anni=75, mu=5.0, s=0.42, xi=-0.22, arrotonda=0.1),
        columns=dict(COLS, massimo='magnitudo più alta registrata nell’anno'),
        dataset='Serie sintetica di 75 magnitudo massime annuali',
        processing=['Massimo annuale = estrazione da una distribuzione generalizzata dei valori estremi con posizione 5,0, scala 0,42 e forma −0,22, per gli anni dal 1950 al 2024.',
                    'Valori arrotondati a 0,1.'],
        limits=['Nessuna variazione della completezza del catalogo, nessuna sequenza di repliche.'],
    ),
    'M14-f': dict(
        planet='Pyra f', family='barren', seed=14061,
        title='La dose di un evento di particelle eccezionale sulla superficie di Pyra f',
        question='Quale dose annua massima viene superata in media una volta ogni 100 anni da una stazione sulla superficie di Pyra f, e come cambia la stima quando un solo evento domina la serie?',
        narrative=[
            'Pyra f è priva di atmosfera e di campo magnetico, e le particelle accelerate dalla sua stella durante i brillamenti raggiungono la superficie. Un dosimetro dietro una schermatura fissa registra dal 1986 la dose assorbita di ogni evento, e la serie conserva la dose più alta di ogni anno, in milligray.',
            'M. A. Xapsos e colleghi hanno costruito un modello delle fluenze dei protoni solari nel caso peggiore in funzione della durata della missione e del livello di confidenza, applicando la teoria dei valori estremi alla distribuzione delle fluenze dei singoli eventi. Il primo modello delle fluenze, costruito da J. H. King, si basava su un ciclo solare in cui un solo evento, quello dell’agosto 1972, dominava la fluenza totale.',
            'Nel generatore la dose segue una distribuzione generalizzata dei valori estremi con forma 0,35, una coda che decresce come una potenza, e il livello vero a 100 anni è 25,9 mGy. L’evento del 2000, 15,3 mGy, supera di oltre il 60% il secondo valore della serie, 9,4 mGy. L’indagine confronta i due modelli e valuta la probabilità di superamento durante una missione di 10 anni.',
        ],
        steps=[
            'Stima con la Gumbel il livello a 100 anni e il tempo di ritorno dell’evento del 2000.',
            'Passa al GEV e confronta livello, ampiezza dell’intervallo e differenza di AIC.',
            'Limita l’analisi agli ultimi 20 anni, che escludono l’evento del 2000, e confronta la stima del GEV.',
        ],
        limitations=['Campione sintetico: la dose dipende dalla schermatura e dallo spettro energetico delle particelle, qui riassunti da un numero per anno, e la serie ignora i cicli di attività della stella.'],
        sources=[
            dict(label='Xapsos e colleghi 1999 · Modello ESP delle fluenze cumulative e degli eventi peggiori, NASA/TP-1999-209763', url='https://ntrs.nasa.gov/citations/20000021506'),
            dict(label='NASA NTRS 20110015785 · Modelli del caso peggiore per l’ambiente di radiazione spaziale', url='https://ntrs.nasa.gov/citations/20110015785'),
        ],
        names=dict(serie='Dose massima annuale da eventi di particelle', ub=' [mGy]', u=' mGy', orizzonte='10', titolo1='Livelli di ritorno della dose', ylab='Dose [mGy]'),
        control_values=dict(tempo=dict(value=100), anni=dict(value=40, max=40)),
        variants=[dict(modello='gev'), dict(modello='gev', anni=20)],
        observe={'3': 'Con la Gumbel il punto dell’evento del 2000 si stacca nettamente sopra la banda, e nel grafico dei quantili i valori più alti cadono sopra la bisettrice; nella serie annuale soltanto quell’evento supera il livello a 100 anni.'},
        interpretation=[
            'Con la Gumbel il livello a 100 anni vale [[v0|Livello di ritorno [mGy]]] mGy, fra [[v0|Limite inferiore al 95% [mGy]]] e [[v0|Limite superiore al 95% [mGy]]] mGy, meno della metà del livello vero di 25,9 mGy. Il modello attribuisce all’evento del 2000 un tempo di ritorno di [[v0|Tempo di ritorno del massimo osservato [anni]]] anni, mentre nel generatore quel valore ha un tempo di ritorno di 27 anni: una coda esponenziale tratta come quasi impossibile un evento che una coda pesante rende ordinario su scala di decenni.',
            'Il GEV stima una forma di [[v1|Forma]], positiva come quella del generatore, e porta il livello a [[v1|Livello di ritorno [mGy]]] mGy con un intervallo da [[v1|Limite inferiore al 95% [mGy]]] a [[v1|Limite superiore al 95% [mGy]]] mGy, che comprende il valore vero; l’evento del 2000 riceve un tempo di ritorno di [[v1|Tempo di ritorno del massimo osservato [anni]]] anni. La differenza di AIC, [[v1|AIC del GEV meno AIC della Gumbel]], è positiva e vicina a zero: con 40 valori il criterio favorisce di poco la Gumbel e fatica a distinguere una coda pesante da una esponenziale, per cui la scelta del modello va motivata anche con la fisica del fenomeno e con il costo di una sottostima.',
            'Con gli ultimi 20 anni, privi dell’evento del 2000, il GEV stima una forma di [[v2|Forma]] e un livello di [[v2|Livello di ritorno [mGy]]] mGy, con un intervallo esteso da [[v2|Limite inferiore al 95% [mGy]]] a [[v2|Limite superiore al 95% [mGy]]] mGy: la serie breve lascia la coda quasi indeterminata. In una missione di 10 anni la probabilità di superare almeno una volta il livello a 100 anni è del [[v0|Probabilità di almeno un superamento in 10 anni [%]]]%, e una schermatura dimensionata su quel livello eredita l’incertezza della coda.',
        ],
        gen=dict(inizio=1986, anni=40, mu=3, s=2, xi=0.35, arrotonda=0.1),
        columns=dict(COLS, massimo='dose assorbita più alta di un evento nell’anno, mGy'),
        dataset='Serie sintetica di 40 dosi massime annuali',
        processing=['Massimo annuale = estrazione da una distribuzione generalizzata dei valori estremi con posizione 3 mGy, scala 2 mGy e forma 0,35, per gli anni dal 1986 al 2025.',
                    'Valori arrotondati a 0,1 mGy.'],
        limits=['Nessun ciclo di attività stellare, nessuna dipendenza fra anni consecutivi.'],
    ),
    'M14-d': dict(
        planet='Pyra d', family='arctic', seed=14041,
        title='Il carico di neve di progetto per la base artica di Pyra d',
        question='Quale carico di neve al suolo con tempo di ritorno di 50 anni va adottato per gli edifici della base artica di Pyra d, e quanto cambia la stima con una serie di 15 inverni?',
        narrative=[
            'Accanto alla base di Pyra d un cuscino nivometrico misura l’equivalente in acqua del manto nevoso, da cui si ricava il carico al suolo in kN/m². La serie riporta il carico più alto di ogni inverno dal 1993 al 2024; nel 2007 il carico ha raggiunto 3,87 kN/m², contro 2,70 del secondo valore.',
            'Nella norma europea EN 1991-1-3 il carico caratteristico della neve al suolo corrisponde a una probabilità di superamento annua di 0,02, cioè al livello di ritorno a 50 anni, come ricordano H. Schellander e colleghi. In 50 anni di vita di un edificio la probabilità che quel livello venga superato almeno una volta è del 63,6%.',
            'Nel generatore i massimi seguono una distribuzione generalizzata dei valori estremi con forma 0,05, e il livello vero a 50 anni è 3,54 kN/m². L’indagine confronta i due modelli sull’intera serie e sugli ultimi 15 inverni, che iniziano dopo il 2007.',
        ],
        steps=[
            'Stima con la Gumbel il livello a 50 anni e confrontalo con il carico del 2007.',
            'Ripeti la stima con gli ultimi 15 inverni.',
            'Passa al GEV con le due lunghezze della serie e confronta forma e limiti dell’intervallo.',
        ],
        limitations=['Campione sintetico: la serie è stazionaria, mentre il riscaldamento climatico può modificare nel tempo la distribuzione dei carichi; per il carico sul tetto servono anche i coefficienti di forma della copertura.'],
        sources=[dict(label='Schellander e colleghi 2021 · Verso una mappa riproducibile dei carichi di neve, Advances in Science and Research 18', url='https://asr.copernicus.org/articles/18/135/2021/')],
        names=dict(serie='Carico di neve massimo annuale', ub=' [kN/m²]', u=' kN/m²', orizzonte='50', titolo1='Livelli di ritorno del carico di neve', ylab='Carico [kN/m²]'),
        control_values=dict(tempo=dict(value=50), anni=dict(value=32, max=32)),
        variants=[dict(anni=15), dict(modello='gev'), dict(modello='gev', anni=15)],
        observe={'3': 'Con la Gumbel il punto dell’inverno del 2007 si stacca nettamente sopra la banda e sopra il livello a 50 anni, e nel grafico dei quantili gli ultimi due valori cadono sopra la bisettrice.'},
        interpretation=[
            'Con la Gumbel e 32 inverni il carico a 50 anni vale [[v0|Livello di ritorno [kN/m²]]] kN/m², fra [[v0|Limite inferiore al 95% [kN/m²]]] e [[v0|Limite superiore al 95% [kN/m²]]] kN/m²: resta sotto il carico misurato nel 2007 e sotto il livello vero di 3,54 kN/m², che l’intervallo esclude. Il modello assegna all’inverno del 2007 un tempo di ritorno di [[v0|Tempo di ritorno del massimo osservato [anni]]] anni, mentre nel generatore quel carico ha un tempo di ritorno di circa 90 anni: la Gumbel segue gli inverni ordinari e tratta il 2007 come un valore quasi impossibile.',
            'Con gli ultimi 15 inverni, dal 2010, la Gumbel stima [[v1|Livello di ritorno [kN/m²]]] kN/m², un valore vicino a quello della serie intera, con un intervallo più largo, da [[v1|Limite inferiore al 95% [kN/m²]]] a [[v1|Limite superiore al 95% [kN/m²]]] kN/m², che esclude anch’esso il valore vero. Il massimo della serie breve, [[v1|Massimo osservato [kN/m²]]] kN/m², ha un tempo di ritorno di [[v1|Tempo di ritorno del massimo osservato [anni]]] anni: chi disponesse soltanto di queste misure ignorerebbe inverni come quello del 2007.',
            'Il GEV sull’intera serie stima una forma di [[v2|Forma]] e un livello di [[v2|Livello di ritorno [kN/m²]]] kN/m², con un intervallo da [[v2|Limite inferiore al 95% [kN/m²]]] a [[v2|Limite superiore al 95% [kN/m²]]] kN/m² che comprende il valore vero. Sugli ultimi 15 inverni la forma diventa [[v3|Forma]], la distribuzione stimata acquista un limite superiore a [[v3|Limite superiore della distribuzione [kN/m²]]] kN/m² e il livello scende a [[v3|Livello di ritorno [kN/m²]]] kN/m², fra [[v3|Limite inferiore al 95% [kN/m²]]] e [[v3|Limite superiore al 95% [kN/m²]]] kN/m². Le differenze di AIC, [[v2|AIC del GEV meno AIC della Gumbel]] e [[v3|AIC del GEV meno AIC della Gumbel]], favoriscono di poco la Gumbel in entrambi i casi. In 50 anni la probabilità di almeno un superamento del livello a 50 anni è del [[v0|Probabilità di almeno un superamento in 50 anni [%]]]%: il valore caratteristico della norma ha una probabilità maggiore della metà di essere superato durante la vita dell’edificio.',
        ],
        gen=dict(inizio=1993, anni=32, mu=1.6, s=0.45, xi=0.05, arrotonda=0.01),
        columns=dict(COLS, anno='anno in cui termina l’inverno', massimo='carico di neve al suolo più alto dell’inverno, kN/m²'),
        dataset='Serie sintetica di 32 carichi di neve massimi annuali',
        processing=['Massimo annuale = estrazione da una distribuzione generalizzata dei valori estremi con posizione 1,6 kN/m², scala 0,45 kN/m² e forma 0,05, per gli inverni dal 1993 al 2024.',
                    'Valori arrotondati a 0,01 kN/m².'],
        limits=['Nessuna tendenza climatica, nessun errore di misura del cuscino nivometrico.'],
    ),
}
