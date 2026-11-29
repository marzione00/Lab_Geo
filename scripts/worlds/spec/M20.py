# M20 · Conteggi: regressione di Poisson con esposizione, sovradispersione e modello di quasi-Poisson.
CODE = r"""# {{campione}}: per ogni unità il conteggio, l'esposizione in {{eu}}, {{x_nome}} e {{g_nome}}.
d <- observations
stopifnot(all(c("{{y}}", "{{esp}}", "{{x}}", "{{g}}") %in% names(d)), all(d${{y}} >= 0), all(d${{esp}} > 0),
          all(d${{g}} %in% c("{{g1}}", "{{g2}}")))
dd <- data.frame(y = d${{y}}, e = d${{esp}}, x = d${{x}}, g = factor(d${{g}}, c("{{g1}}", "{{g2}}")))

# Modello lineare sui conteggi o sui tassi, oppure modello con legame logaritmico e varianza di Poisson,
# con dispersione fissata a 1 o stimata; l'esposizione entra come offset log(e) oppure viene ignorata.
rhs <- if (p$modello == "completo") "x + g" else "g"
off <- p$esposizione == "considerata"
lineare <- p$famiglia == "lineare"
fit <- if (lineare) lm(as.formula(paste(if (off) "I(y / e)" else "y", "~", rhs)), data = dd) else
  glm(as.formula(paste("y ~", rhs, if (off) "+ offset(log(e))" else "")),
      family = if (p$famiglia == "poisson") poisson() else quasipoisson(), data = dd)

# Rapporto fra i tassi dei due gruppi e variazione percentuale per {{dx}} {{xu}}, con intervalli di Wald al
# 95%; parametro di dispersione di Pearson; conteggio previsto per {{nuovo_testo}}.
z <- qnorm(0.975)
bg <- paste0("g", levels(dd$g)[2])
nuovo <- data.frame(x = {{nx}}, g = factor("{{ng}}", levels(dd$g)), e = {{ne}})
if (lineare) {
  mu <- fitted(fit) * if (off) dd$e else 1
  medio <- data.frame(x = mean(dd$x), g = factor(levels(dd$g), levels(dd$g)), e = mean(dd$e))
  m2 <- predict(fit, medio)
  rr <- c(m2[[2]] / m2[[1]], NA_real_, NA_real_)
  dx <- NA_real_
  disp <- NA_real_
  prev <- as.numeric(predict(fit, nuovo, interval = "confidence")) * if (off) nuovo$e else 1
} else {
  mu <- fitted(fit)
  rr <- exp(coef(fit)[[bg]] + c(0, -1, 1) * z * sqrt(vcov(fit)[bg, bg]))
  dx <- if (p$modello == "completo") 100 * (exp(coef(fit)[["x"]] * {{dx}}) - 1) else NA_real_
  disp <- sum(residuals(fit, type = "pearson")^2) / df.residual(fit)
  pr <- predict(fit, nuovo, se.fit = TRUE)
  prev <- exp(pr$fit + c(0, -1, 1) * z * pr$se.fit)
}
metrics <- metric(
  "Unità" = nrow(dd),
  "Conteggio totale" = sum(dd$y),
  "Media dei conteggi" = f(mean(dd$y)),
  "Varianza dei conteggi" = f(var(dd$y)),
  "Rapporto fra i tassi {{g2}}/{{g1}}" = f(rr[1]),
  "Limite inferiore al 95%" = f(rr[2]),
  "Limite superiore al 95%" = f(rr[3]),
  "Variazione per {{dx}} {{xu}} di {{x_breve}} [%]" = f(dx),
  "Parametro di dispersione" = f(disp),
  "Unità con previsione negativa" = sum(mu < 0),
  "Conteggio previsto per {{nuovo_testo}}" = f(prev[1]),
  "Limite inferiore della previsione" = f(prev[2]),
  "Limite superiore della previsione" = f(prev[3])
)
mu <- pmax(mu, 0.05)
data <- data.frame(d, previsto = round(mu, 3), residuo_pearson = round((dd$y - mu) / sqrt(mu), 3))

# Tassi osservati e curve stimate per gruppo; residui di Pearson contro i valori attesi; frequenze osservate
# dei conteggi confrontate con quelle attese sommando le probabilità di Poisson delle singole unità.
nome <- c(lineare = "lineare", poisson = "di Poisson", quasipoisson = "di quasi-Poisson")[[p$famiglia]]
griglia <- expand.grid(x = seq(min(dd$x), max(dd$x), length.out = 60), g = levels(dd$g))
griglia$g <- factor(griglia$g, levels(dd$g))
griglia$e <- mean(dd$e)
curva <- predict(fit, griglia, type = "response")
griglia$tasso <- if (lineare && off) curva else curva / griglia$e
colori <- setNames(col_geo[1:2], levels(dd$g))
g1 <- ggplot(dd, aes(x, y / e, colour = g)) + geom_point(alpha = 0.7, size = 2) +
  geom_line(data = griglia, aes(x, tasso, colour = g), linewidth = 1.1) +
  geom_hline(yintercept = 0, colour = "grey60") + scale_colour_manual(values = colori) +
  labs(title = "Tassi osservati e stimati", subtitle = paste("Modello", nome, "· esposizione", p$esposizione),
       x = "{{x_asse}}", y = "{{tasso_asse}}", colour = NULL)
res <- data.frame(mu = mu, r = (dd$y - mu) / sqrt(mu), g = dd$g)
g2 <- ggplot(res, aes(mu, r, colour = g)) +
  geom_hline(yintercept = c(-2, 0, 2), colour = c("grey70", "grey50", "grey70")) +
  geom_point(alpha = 0.7, size = 2) + scale_x_log10() + scale_colour_manual(values = colori) +
  labs(title = "Residui di Pearson", subtitle = "Scarto diviso per la radice del conteggio atteso",
       x = "Conteggio atteso (scala logaritmica)", y = "Residuo di Pearson", colour = NULL)
qmax <- floor(quantile(dd$y, 0.98))
w <- max(1, ceiling((qmax + 1) / min(45, max(8, nrow(dd) / 3))))
k <- 0:max(dd$y)
classe <- (k %/% w) * w
fr <- data.frame(k = rep(sort(unique(classe)), 2) + (w - 1) / 2,
                 n = c(tapply(tabulate(dd$y + 1, length(k)), classe, sum),
                       tapply(sapply(k, function(j) sum(dpois(j, mu))), classe, sum)),
                 tipo = factor(rep(c("Osservate", "Attese con Poisson"), each = length(unique(classe))),
                               c("Osservate", "Attese con Poisson")))
g3 <- ggplot(fr[fr$k <= qmax, ], aes(k, n, fill = tipo)) +
  geom_col(position = position_dodge(width = 0.8 * w), width = 0.75 * w) +
  scale_fill_manual(values = c("Osservate" = "#122D3B", "Attese con Poisson" = col_geo[2])) +
  labs(title = "Frequenze dei conteggi",
       subtitle = if (w == 1) "Unità con ciascun conteggio, osservate e attese" else
         paste("Unità per classi di", w, "valori di conteggio, osservate e attese"),
       x = "{{conteggio_asse}}", y = "Unità", fill = NULL)
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M20',
    prerequisites=['M07', 'M20'],
    preparation='Distribuzione di Poisson, regressione lineare, logaritmo ed esponenziale, intervalli di confidenza.',
    formula=r'\begin{gathered}y_i\sim\mathrm{Poisson}(\mu_i),\qquad \log\mu_i=\log e_i+\beta_0+\beta_1 x_i+\beta_2 g_i\\ \mathrm{RR}=e^{\beta_2},\qquad \hat\phi=\dfrac{1}{n-p}\sum_i\dfrac{(y_i-\hat\mu_i)^2}{\hat\mu_i},\qquad \mathrm{Var}(y_i)=\phi\,\mu_i\end{gathered}',
    formulaExplanation='Il modello di Poisson con legame logaritmico descrive il conteggio atteso come prodotto dell’esposizione e di un tasso che dipende in modo moltiplicativo dalle covariate: log e entra nel predittore come offset, con coefficiente fissato a 1. e^β₂ è il rapporto fra i tassi dei due gruppi a parità di covariata, e 100·(e^(β₁Δx) − 1) la variazione percentuale del tasso per un incremento Δx. Nel modello di Poisson varianza e media coincidono; il parametro di dispersione φ, stimato dai residui di Pearson con n − p gradi di libertà, misura il loro rapporto, e il modello di quasi-Poisson usa la stessa media con varianza φμ, per cui gli errori standard crescono di un fattore √φ.',
    controls=[
        dict(key='famiglia', type='select', label='Modello', value='poisson',
             options=[dict(value='lineare', label='Lineare, con i minimi quadrati'), dict(value='poisson', label='Di Poisson, con legame logaritmico'), dict(value='quasipoisson', label='Di quasi-Poisson, con dispersione stimata')]),
        dict(key='esposizione', type='select', label='Esposizione', value='considerata',
             options=[dict(value='considerata', label='Considerata: offset nel modello di Poisson, tasso nel modello lineare'), dict(value='ignorata', label='Ignorata')]),
        dict(key='modello', type='select', label='Predittori', value='completo',
             options=[dict(value='completo', label='Covariata e gruppo'), dict(value='ridotto', label='Solo gruppo')]),
    ],
    code=CODE,
    limitations=[
        'Il modello di quasi-Poisson corregge gli errori standard e lascia invariate le stime; la sua varianza proporzionale alla media è un’ipotesi, e un modello binomiale negativo, con varianza che cresce con il quadrato della media, pesa in modo diverso conteggi piccoli e grandi.',
        'Gli intervalli di Wald sono approssimati e peggiorano con pochi eventi; gli intervalli di verosimiglianza profilo, calcolati in R da confint, sono più affidabili.',
        'Le unità sono trattate come indipendenti: conteggi vicini nello spazio o nel tempo possono essere correlati, e la correlazione si aggiunge alla sovradispersione.',
    ],
    sources=[dict(label='Nelder e Wedderburn 1972 · Generalized linear models, Journal of the Royal Statistical Society A 135', url='https://doi.org/10.2307/2344614'),
             dict(label='Ver Hoef e Boveng 2007 · Quasi-Poisson vs. negative binomial regression: how should we model overdispersed count data?, Ecology 88', url='https://doi.org/10.1890/07-0043.1')],
    reading='[[Unità]] unità con [[Conteggio totale]] eventi in tutto, media [[Media dei conteggi]] e varianza [[Varianza dei conteggi]]. Modello [[o.famiglia]]; esposizione [[p.esposizione]]; predittori: [[o.modello]]. Rapporto fra i tassi {{g2}}/{{g1}}: [[Rapporto fra i tassi {{g2}}/{{g1}}]], con intervallo al 95% da [[Limite inferiore al 95%]] a [[Limite superiore al 95%]]; variazione percentuale per {{dx}} {{xu}} di {{x_breve}}: [[Variazione per {{dx}} {{xu}} di {{x_breve}} [%]]]. Parametro di dispersione: [[Parametro di dispersione]]; unità con previsione negativa: [[Unità con previsione negativa]]. Conteggio atteso per {{nuovo_testo}}: [[Conteggio previsto per {{nuovo_testo}}]], con intervallo al 95% da [[Limite inferiore della previsione]] a [[Limite superiore della previsione]].',
    variants=[],
    guide=dict(
        introduction='Molte grandezze geologiche sono conteggi: frane, crateri, terremoti, fulmini. La soluzione confronta un modello lineare con il modello di Poisson con legame logaritmico, introduce l’esposizione come offset, misura la sovradispersione con il parametro di Pearson, la corregge con il modello di quasi-Poisson e verifica l’adattamento con i residui e con le frequenze dei conteggi.',
        hints=[
            'Perché un conteggio osservato su un’area doppia tende a essere doppio, e come si porta questa proporzionalità nel modello senza stimare un coefficiente?',
            'Che cosa significa un coefficiente in un modello con legame logaritmico, e perché lo si riporta come rapporto fra tassi?',
            'Se la varianza dei conteggi supera la media, quali conclusioni del modello di Poisson diventano troppo ottimistiche?',
        ],
        stages=[
            dict(title='Controllare i conteggi', blocks=[0],
                 explanation='Il codice verifica le colonne, controlla che i conteggi siano non negativi, le esposizioni positive e i gruppi fra i due previsti, e raccoglie le variabili in una tabella con nomi brevi.',
                 observe='Il file contiene [[v0|Unità]] unità con [[v0|Conteggio totale]] eventi in tutto.'),
            dict(title='Stimare il modello', blocks=[1],
                 explanation='Con il modello lineare lm stima i coefficienti con i minimi quadrati sui conteggi, oppure sui tassi quando l’esposizione è considerata. Con i modelli di Poisson e di quasi-Poisson glm usa il legame logaritmico e aggiunge offset(log(e)), un termine con coefficiente fissato a 1 che trasforma il modello del conteggio in un modello del tasso. Il modello ridotto contiene soltanto il gruppo.',
                 observe='Con i parametri iniziali il parametro di dispersione vale [[v0|Parametro di dispersione]].'),
            dict(title='Calcolare effetti, dispersione e previsioni', blocks=[2],
                 explanation='Con il legame logaritmico l’esponenziale del coefficiente del gruppo è il rapporto fra i tassi, con intervallo di Wald ottenuto dall’errore standard, e 100·(exp(β·Δx) − 1) è la variazione percentuale per un incremento Δx della covariata. Il parametro di dispersione divide la somma dei quadrati dei residui di Pearson per i gradi di libertà residui. Per il modello lineare il rapporto è calcolato fra le previsioni dei due gruppi alla media della covariata, e il codice conta le unità con previsione negativa.',
                 observe='Con i parametri iniziali il rapporto fra i tassi {{g2}}/{{g1}} vale [[v0|Rapporto fra i tassi {{g2}}/{{g1}}]].'),
            dict(title='Rappresentare tassi, residui e frequenze', blocks=[3],
                 explanation='Il primo grafico riporta i tassi osservati, cioè i conteggi divisi per l’esposizione, con le curve stimate per i due gruppi all’esposizione media. Il secondo mostra i residui di Pearson in funzione del conteggio atteso: con un modello adeguato stanno per lo più fra −2 e 2. Il terzo confronta il numero di unità con ciascun conteggio con quello atteso, ottenuto sommando le probabilità di Poisson delle singole unità; quando i valori sono molti il codice li raggruppa in classi.',
                 observe='Un eccesso di zeri e una coda lunga nelle frequenze osservate indicano sovradispersione.'),
        ],
        interpretation=[],
        alternatives=[
            'Il modello binomiale negativo, stimato in R con glm.nb del pacchetto MASS, descrive la sovradispersione con una varianza che cresce con il quadrato della media; J. M. Ver Hoef e P. L. Boveng discutono quando preferirlo al modello di quasi-Poisson.',
            'I modelli a effetti casuali e i processi di Cox log-gaussiani, usati per le frane da L. Lombardo e colleghi, aggiungono una variabilità correlata nello spazio o nel tempo.',
            'I modelli con eccesso di zeri separano le unità in cui l’evento può accadere da quelle in cui resta sempre assente.',
        ],
        pitfalls=[
            'Modellare conteggi con la regressione lineare: previsioni negative, varianza trattata come costante ed effetti additivi per un processo moltiplicativo.',
            'Dimenticare l’esposizione: unità più grandi o osservate più a lungo raccolgono più eventi, e il confronto fra gruppi può invertirsi.',
            'Leggere gli intervalli del modello di Poisson quando il parametro di dispersione è molto maggiore di 1: la precisione risulta sovrastimata.',
        ],
    ),
)

WORLDS = {
    'M20-b': dict(
        planet='Tiche b', family='barren', seed=20021,
        title='Crateri e aree di conteggio su due unità di Tiche b',
        question='Quanto è più giovane la colata di lava di Tiche b rispetto alla pianura su cui poggia, se i crateri sono stati contati su aree di estensione molto diversa?',
        narrative=[
            'Su Tiche b una colata di lava ricopre parte di una pianura più antica. In 40 aree campione, 18 sulla pianura e 22 sulla colata, sono stati contati i crateri con diametro di almeno 500 m; per ogni area sono note la superficie e la distanza dal cratere maggiore della regione.',
            'Il Crater Analysis Techniques Working Group ha raccomandato di associare ai conteggi di crateri un’incertezza di Poisson, pari alla radice del numero di crateri. Sulle superfici giovani i crateri sono rari e si contano su aree più ampie: nel generatore le aree della colata misurano da 400 a 1500 km² e quelle della pianura da 50 a 200 km², e la densità di crateri della colata è un quinto di quella della pianura. A. S. McEwen ed E. B. Bierhaus ricordano che i crateri secondari, prodotti dai frammenti espulsi da un grande impatto, possono alterare molto le densità dei crateri piccoli; nel generatore la densità diminuisce del 33% ogni 100 km di distanza dal cratere maggiore.',
            'L’indagine stima il rapporto fra le densità di crateri delle due unità con il modello di Poisson, con e senza l’offset della superficie, e valuta il ruolo della distanza dal cratere maggiore.',
        ],
        steps=[
            'Leggi il rapporto fra i tassi della colata e della pianura con l’esposizione considerata.',
            'Ignora l’esposizione e confronta rapporto e parametro di dispersione.',
            'Togli la distanza dai predittori e confronta il parametro di dispersione.',
        ],
        limitations=['Campione sintetico: i conteggi reali dipendono anche dalla saturazione, dalla cancellazione dei crateri e dalla qualità delle immagini, qui assenti.'],
        sources=[dict(label='Crater Analysis Techniques Working Group 1979 · Standard techniques for presentation and analysis of crater size-frequency data, Icarus 37', url='https://doi.org/10.1016/0019-1035(79)90009-5'),
                 dict(label='McEwen e Bierhaus 2006 · The importance of secondary cratering to age constraints on planetary surfaces, Annual Review of Earth and Planetary Sciences 34', url='https://doi.org/10.1146/annurev.earth.34.031405.125018')],
        names=dict(campione='Crateri con diametro di almeno 500 m contati in aree campione di due unità', eu='km²',
                   x_nome='la distanza dal cratere maggiore', g_nome='l’unità geologica', y='crateri', esp='superficie_km2',
                   x='distanza_km', g='unita_geologica', g1='pianura antica', g2='colata recente', dx='100', xu='km',
                   x_breve='distanza', nx='100', ng='colata recente', ne='500',
                   nuovo_testo='500 km² della colata recente a 100 km dal cratere maggiore',
                   x_asse='Distanza dal cratere maggiore [km]', tasso_asse='Crateri per km²', conteggio_asse='Crateri per area campione'),
        variants=[dict(esposizione='ignorata'), dict(modello='ridotto')],
        observe={'3': 'Nel grafico dei tassi i punti della pianura stanno molto sopra quelli della colata e le due curve scendono con la distanza dal cratere maggiore; i residui di Pearson restano fra −2 e 2, e le frequenze dei conteggi, raggruppate in classi, seguono quelle attese.'},
        interpretation=[
            'Con l’offset della superficie il rapporto fra le densità di crateri della colata e della pianura vale [[v0|Rapporto fra i tassi colata recente/pianura antica]], con intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]], vicino al valore 0,2 del generatore; il parametro di dispersione, [[v0|Parametro di dispersione]], è compatibile con l’incertezza di Poisson. Se il flusso di impatti è rimasto costante, la densità di crateri è proporzionale all’età e la colata ha circa un quinto dell’età della pianura. Per 500 km² della colata a 100 km dal cratere maggiore il modello prevede in media [[v0|Conteggio previsto per 500 km² della colata recente a 100 km dal cratere maggiore]] crateri.',
            'Ignorando la superficie il modello confronta i conteggi per area campione: la colata, contata su aree molto più grandi, ha in media più crateri per area della pianura, e il rapporto diventa [[v1|Rapporto fra i tassi colata recente/pianura antica]], con intervallo da [[v1|Limite inferiore al 95%]] a [[v1|Limite superiore al 95%]]. L’ordine di età risulta invertito, e il parametro di dispersione sale a [[v1|Parametro di dispersione]] perché la variabilità delle superfici entra nei residui.',
            'Togliendo la distanza dai predittori il rapporto cambia poco, [[v2|Rapporto fra i tassi colata recente/pianura antica]], perché nel generatore la distanza non dipende dall’unità; il parametro di dispersione sale però a [[v2|Parametro di dispersione]]. I crateri secondari vicini al cratere maggiore producono una variabilità che un modello di Poisson privo di quella covariata interpreta come sovradispersione; il modello completo stima una variazione della densità ogni 100 km pari a [[v0|Variazione per 100 km di distanza [%]]]%, contro il 33% in meno del generatore.',
        ],
        gen=dict(n=40, esp=[50, 200], esp2=[400, 1500], cifre_esp=0, x=[20, 300], cifre_x=0, p2=0.5, b0=-1.2, bx=-0.004,
                 bg=-1.61, k=0, prefisso='A', gruppi=['pianura antica', 'colata recente']),
        columns=dict(area='identificativo dell’area campione', crateri='numero di crateri con diametro di almeno 500 m',
                     superficie_km2='superficie dell’area campione, km²', distanza_km='distanza dal centro del cratere maggiore, km',
                     unita_geologica='unità geologica: pianura antica o colata recente'),
        dataset='Campione sintetico di 40 aree di conteggio dei crateri su due unità geologiche',
        processing=['Unità estratta con probabilità 0,5 di colata recente; superficie uniforme fra 50 e 200 km² sulla pianura e fra 400 e 1500 km² sulla colata; distanza uniforme fra 20 e 300 km.',
                    'Densità per km² pari a exp(−1,2 − 0,004·distanza − 1,61·colata); conteggio di Poisson con media pari alla densità per la superficie.',
                    'Superficie e distanza arrotondate all’unità.'],
        limits=['Una sola classe di diametro, nessuna saturazione, nessun cratere cancellato.'],
    ),
    'M20-c': dict(
        planet='Tiche c', family='volcanic', seed=20031,
        title='Terremoti e sollevamento del suolo nella caldera di Tiche c',
        question='Il settore periferico della caldera di Tiche c è davvero meno sismico di quello centrale, una volta considerata la diversa velocità di sollevamento del suolo?',
        narrative=[
            'In una caldera di Tiche c in fase di sollevamento la rete sismica registra ogni giorno i terremoti vulcano-tettonici di due settori, centrale e periferico. Il campione contiene 160 registrazioni giornaliere: per ognuna sono noti il numero di terremoti, le ore di funzionamento della rete e la velocità di sollevamento misurata dalla stazione GNSS del settore.',
            'A. Bevilacqua e colleghi hanno osservato ai Campi Flegrei una stretta correlazione temporale fra velocità di deformazione e sismicità, e G. Chiodini e colleghi hanno mostrato che dal 2000 la sismicità della caldera si presenta soprattutto in sciami. Nel generatore il tasso orario cresce dell’82% circa per ogni mm/giorno di sollevamento, il settore periferico ha metà del tasso di quello centrale a parità di sollevamento e un fattore gamma con forma 2,5 riproduce gli sciami; il settore centrale si solleva da 0,5 a 3 mm/giorno, quello periferico da 0 a 1,5.',
            'L’indagine stima l’effetto del settore con e senza la velocità di sollevamento e confronta gli intervalli del modello di Poisson con quelli del modello di quasi-Poisson.',
        ],
        steps=[
            'Leggi rapporto fra i tassi e parametro di dispersione del modello completo.',
            'Passa al modello di quasi-Poisson e confronta gli intervalli.',
            'Togli la velocità di sollevamento dai predittori e confronta il rapporto fra i tassi.',
        ],
        limitations=['Campione sintetico: nelle sequenze reali i giorni consecutivi sono correlati e gli sciami durano spesso più di un giorno.'],
        sources=[dict(label='Bevilacqua e colleghi 2024 · Accelerating upper crustal deformation and seismicity of Campi Flegrei caldera (Italy), during the 2000–2023 unrest, Communications Earth & Environment 5', url='https://doi.org/10.1038/s43247-024-01865-y'),
                 dict(label='Chiodini e colleghi 2017 · Clues on the origin of post-2000 earthquakes at Campi Flegrei caldera (Italy), Scientific Reports 7', url='https://doi.org/10.1038/s41598-017-04845-9')],
        names=dict(campione='Terremoti vulcano-tettonici registrati ogni giorno nei due settori della caldera', eu='ore',
                   x_nome='la velocità di sollevamento del suolo', g_nome='il settore', y='terremoti', esp='ore_rete',
                   x='sollevamento_mm_giorno', g='settore', g1='centrale', g2='periferico', dx='1', xu='mm/giorno',
                   x_breve='sollevamento', nx='2', ng='centrale', ne='24',
                   nuovo_testo='un giorno di 24 ore nel settore centrale con sollevamento di 2 mm/giorno',
                   x_asse='Velocità di sollevamento [mm/giorno]', tasso_asse='Terremoti per ora', conteggio_asse='Terremoti per settore e giorno'),
        variants=[dict(famiglia='quasipoisson'), dict(modello='ridotto'), dict(famiglia='quasipoisson', modello='ridotto')],
        observe={'3': 'Nel grafico dei tassi i punti del settore periferico si concentrano a sinistra, dove il sollevamento è lento, e alcuni giorni del settore centrale hanno tassi molto alti; 19 residui di Pearson su 160 escono dalla fascia fra −2 e 2, e le frequenze osservate hanno più zeri di quelle attese.'},
        interpretation=[
            'Il modello di Poisson completo stima per il settore periferico un tasso pari a [[v0|Rapporto fra i tassi periferico/centrale]] volte quello del settore centrale a parità di sollevamento, con intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]], e una variazione del tasso pari a [[v0|Variazione per 1 mm/giorno di sollevamento [%]]]% per ogni mm/giorno; il generatore usa 0,5 e 82%. Il parametro di dispersione vale [[v0|Parametro di dispersione]]: gli sciami portano la varianza oltre il doppio di quella di Poisson.',
            'Con il modello di quasi-Poisson le stime restano le stesse e gli errori standard crescono di un fattore pari alla radice del parametro di dispersione. I limiti dell’intervallo del rapporto passano da [[v0|Limite inferiore al 95%]] e [[v0|Limite superiore al 95%]] a [[v1|Limite inferiore al 95%]] e [[v1|Limite superiore al 95%]], e quelli dell’intervallo del conteggio atteso per un giorno di 24 ore nel settore centrale con sollevamento di 2 mm/giorno, stimato in [[v0|Conteggio previsto per un giorno di 24 ore nel settore centrale con sollevamento di 2 mm/giorno]] terremoti, passano da [[v0|Limite inferiore della previsione]] e [[v0|Limite superiore della previsione]] a [[v1|Limite inferiore della previsione]] e [[v1|Limite superiore della previsione]].',
            'Togliendo la velocità di sollevamento il rapporto fra i tassi scende a [[v2|Rapporto fra i tassi periferico/centrale]], con intervallo da [[v2|Limite inferiore al 95%]] a [[v2|Limite superiore al 95%]]: il settore periferico si solleva più lentamente, e il modello ridotto attribuisce al settore anche l’effetto della deformazione. Il parametro di dispersione sale a [[v2|Parametro di dispersione]], e con il modello di quasi-Poisson l’intervallo del modello ridotto, da [[v3|Limite inferiore al 95%]] a [[v3|Limite superiore al 95%]], esclude ancora il valore del modello completo: allargare gli intervalli tiene conto della sovradispersione e lascia intatta la distorsione dovuta alla covariata omessa.',
        ],
        gen=dict(n=160, esp=[12, 24], cifre_esp=1, x=[0.5, 3], x2=[0, 1.5], cifre_x=2, p2=0.5, b0=-2.3, bx=0.6, bg=-0.69,
                 k=2.5, prefisso='G', gruppi=['centrale', 'periferico']),
        columns=dict(giorno_settore='identificativo della registrazione giornaliera', terremoti='numero di terremoti vulcano-tettonici registrati',
                     ore_rete='ore di funzionamento della rete nel giorno', sollevamento_mm_giorno='velocità di sollevamento del suolo, mm/giorno',
                     settore='settore della caldera: centrale o periferico'),
        dataset='Campione sintetico di 160 registrazioni giornaliere di terremoti vulcano-tettonici in due settori di una caldera',
        processing=['Settore estratto con probabilità 0,5 di periferico; ore di funzionamento uniformi fra 12 e 24; sollevamento uniforme fra 0,5 e 3 mm/giorno nel settore centrale e fra 0 e 1,5 mm/giorno in quello periferico.',
                    'Tasso orario pari a exp(−2,3 + 0,6·sollevamento − 0,69·periferico), moltiplicato per un fattore gamma con media 1 e forma 2,5; conteggio di Poisson con media pari al tasso per le ore.',
                    'Ore arrotondate a 0,1 e sollevamento a 0,01 mm/giorno.'],
        limits=['Giorni indipendenti, nessuna variazione della soglia di rilevamento della rete.'],
    ),
    'M20-e': dict(
        planet='Tiche e', family='gas', seed=20075,
        title='I fulmini di Tiche e osservati da una sonda in orbita polare',
        question='I fulmini di Tiche e sono più frequenti nell’emisfero nord e alle alte latitudini, e quanto sono affidabili gli intervalli di un modello di Poisson quando i fulmini arrivano a raffiche?',
        narrative=[
            'Una sonda in orbita polare attorno al gigante gassoso Tiche e registra gli impulsi radio dei fulmini durante i passaggi sopra il pianeta. Il campione contiene 120 segmenti di osservazione, 53 nell’emisfero nord e 67 in quello sud: per ognuno sono noti il numero di impulsi, la durata in minuti e la latitudine assoluta del punto osservato.',
            'S. Brown e colleghi hanno rilevato con il radiometro a microonde della sonda Juno 377 impulsi di fulmini di Giove nelle prime otto orbite: i fulmini erano frequenti nelle regioni polari, assenti vicino all’equatore e più numerosi nell’emisfero nord oltre i 40 gradi di latitudine. Nel generatore il tasso cresce del 78% circa ogni 10 gradi di latitudine ed è più alto del 40% circa nell’emisfero nord; un fattore gamma con forma 0,5 riproduce temporali che si accendono e si spengono e rende i conteggi molto più dispersi di quelli di Poisson.',
            'L’indagine confronta gli intervalli del modello di Poisson con quelli del modello di quasi-Poisson e mostra che cosa produce un modello lineare su conteggi così dispersi.',
        ],
        steps=[
            'Leggi parametro di dispersione e intervallo del rapporto fra i tassi nel modello di Poisson.',
            'Passa al modello di quasi-Poisson e confronta gli intervalli.',
            'Passa al modello lineare e conta le previsioni negative.',
        ],
        limitations=['Campione sintetico: i rilevamenti reali dipendono dalla geometria di osservazione e dalla sensibilità dello strumento, che variano lungo l’orbita.'],
        sources=[dict(label='Brown e colleghi 2018 · Prevalent lightning sferics at 600 megahertz near Jupiter’s poles, Nature 558', url='https://doi.org/10.1038/s41586-018-0156-5')],
        names=dict(campione='Impulsi di fulmini registrati nei segmenti dei passaggi della sonda', eu='minuti',
                   x_nome='la latitudine assoluta', g_nome='l’emisfero', y='impulsi', esp='minuti', x='latitudine_assoluta',
                   g='emisfero', g1='sud', g2='nord', dx='10', xu='gradi', x_breve='latitudine', nx='70', ng='nord', ne='20',
                   nuovo_testo='20 minuti di osservazione a 70° di latitudine nord',
                   x_asse='Latitudine assoluta [°]', tasso_asse='Impulsi per minuto', conteggio_asse='Impulsi per segmento'),
        variants=[dict(famiglia='quasipoisson'), dict(famiglia='lineare')],
        observe={'3': 'Nel grafico dei tassi i segmenti vicini all’equatore hanno tassi nulli o quasi nulli e pochi segmenti ad alta latitudine raggiungono valori molto alti; i residui di Pearson arrivano oltre 20, e nelle frequenze la classe più bassa contiene molte più unità di quelle attese.'},
        interpretation=[
            'Il modello di Poisson stima un tasso [[v0|Rapporto fra i tassi nord/sud]] volte più alto nell’emisfero nord, con intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]], e una variazione pari a [[v0|Variazione per 10 gradi di latitudine [%]]]% ogni 10 gradi di latitudine. Il parametro di dispersione vale però [[v0|Parametro di dispersione]]: la varianza dei conteggi, [[v0|Varianza dei conteggi]], supera di molto la media, [[v0|Media dei conteggi]], anche dopo aver tenuto conto di durata, latitudine ed emisfero.',
            'Con il modello di quasi-Poisson gli errori standard crescono di un fattore pari alla radice del parametro di dispersione, circa 4,3. L’intervallo del rapporto si allarga fino a comprendere 1, da [[v1|Limite inferiore al 95%]] a [[v1|Limite superiore al 95%]], e i limiti dell’intervallo del conteggio atteso per 20 minuti di osservazione a 70° di latitudine nord passano da [[v0|Limite inferiore della previsione]] e [[v0|Limite superiore della previsione]] a [[v1|Limite inferiore della previsione]] e [[v1|Limite superiore della previsione]]. Il valore del generatore, circa 16, cade fuori dall’intervallo di Poisson e dentro quello di quasi-Poisson: con conteggi così dispersi gli intervalli di Poisson danno una precisione apparente.',
            'Il modello lineare produce [[v2|Unità con previsione negativa]] previsioni negative su 120 segmenti, perché una retta segue male tassi quasi nulli all’equatore e alti vicino ai poli. Nelle frequenze le unità con al massimo un impulso sono 80, contro circa 47 attese da Poisson, e quattro segmenti superano i 50 impulsi: la distribuzione ha più zeri e una coda più lunga di quella di Poisson, una forma che un modello binomiale negativo descrive in modo esplicito.',
        ],
        gen=dict(n=120, esp=[5, 40], cifre_esp=1, x=[0, 85], cifre_x=1, p2=0.5, b0=-4.6, bx=0.0576, bg=0.34, k=0.5,
                 prefisso='P', gruppi=['sud', 'nord']),
        columns=dict(segmento='identificativo del segmento di osservazione', impulsi='numero di impulsi radio di fulmini',
                     minuti='durata dell’osservazione, minuti', latitudine_assoluta='latitudine assoluta del punto osservato, gradi',
                     emisfero='emisfero: nord o sud'),
        dataset='Campione sintetico di 120 segmenti di osservazione dei fulmini da una sonda in orbita polare',
        processing=['Emisfero estratto con probabilità 0,5 di nord; durata uniforme fra 5 e 40 minuti e latitudine assoluta uniforme fra 0 e 85 gradi.',
                    'Tasso per minuto pari a exp(−4,6 + 0,0576·latitudine + 0,34·nord), moltiplicato per un fattore gamma con media 1 e forma 0,5; conteggio di Poisson con media pari al tasso per la durata.',
                    'Durata e latitudine arrotondate a 0,1.'],
        limits=['Segmenti indipendenti, sensibilità dello strumento costante.'],
    ),
    'M20-f': dict(
        planet='Tiche f', family='gaia', seed=20061,
        title='Le frane innescate da un nubifragio sui versanti di Tiche f',
        question='Quante frane ci si deve attendere su un versante di Tiche f in funzione di pendenza e litologia, e perché un modello lineare descrive male questi conteggi?',
        narrative=[
            'Dopo un nubifragio su una regione collinare di Tiche f sono state censite le frane superficiali innescate in 180 unità di versante. Per ogni unità sono noti l’area, da 0,05 a 0,6 km², la pendenza media e la litologia prevalente, arenarie oppure argilliti.',
            'L. Lombardo e colleghi descrivono il numero di frane in ogni suddivisione del territorio con una distribuzione di Poisson, la cui media, detta intensità, dipende dalle condizioni del versante. Nel generatore il tasso per km² cresce del 290% circa ogni 10 gradi di pendenza ed è doppio sulle argilliti, e il conteggio segue una distribuzione di Poisson priva di variabilità aggiuntiva.',
            'L’indagine confronta il modello di Poisson con l’offset dell’area con un modello lineare sui tassi e valuta che cosa cambia quando l’area delle unità viene ignorata.',
        ],
        steps=[
            'Leggi rapporto fra i tassi, variazione per 10 gradi e parametro di dispersione del modello di Poisson.',
            'Passa al modello lineare e conta le unità con previsione negativa.',
            'Ignora l’esposizione e confronta parametro di dispersione e conteggio atteso.',
        ],
        limitations=['Campione sintetico: le frane reali dipendono anche dalla distribuzione della pioggia e dalla correlazione spaziale fra versanti vicini, qui assenti.'],
        sources=[dict(label='Lombardo e colleghi 2020 · Space-time landslide predictive modelling, Earth-Science Reviews 209', url='https://doi.org/10.1016/j.earscirev.2020.103318')],
        names=dict(campione='Frane innescate da un nubifragio nelle unità di versante', eu='km²', x_nome='la pendenza media',
                   g_nome='la litologia prevalente', y='frane', esp='area_km2', x='pendenza', g='litologia', g1='arenarie',
                   g2='argilliti', dx='10', xu='gradi', x_breve='pendenza', nx='38', ng='argilliti', ne='0.4',
                   nuovo_testo='un versante di 0,4 km² con pendenza di 38° su argilliti',
                   x_asse='Pendenza media [°]', tasso_asse='Frane per km²', conteggio_asse='Frane per unità di versante'),
        variants=[dict(famiglia='lineare'), dict(esposizione='ignorata'), dict(famiglia='quasipoisson')],
        observe={'3': 'Nel grafico dei tassi le curve del modello di Poisson crescono in modo esponenziale con la pendenza e seguono i punti di entrambe le litologie; i residui di Pearson stanno quasi tutti fra −2 e 2, e le frequenze osservate dei conteggi ricalcano quelle attese.'},
        interpretation=[
            'Il modello di Poisson con l’offset dell’area stima sulle argilliti un tasso [[v0|Rapporto fra i tassi argilliti/arenarie]] volte quello delle arenarie, con intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]], e una variazione del tasso pari a [[v0|Variazione per 10 gradi di pendenza [%]]]% ogni 10 gradi di pendenza, vicini ai valori del generatore. Il parametro di dispersione vale [[v0|Parametro di dispersione]]: la varianza residua coincide con quella di Poisson, e il modello di quasi-Poisson lascia l’intervallo quasi invariato, da [[v3|Limite inferiore al 95%]] a [[v3|Limite superiore al 95%]].',
            'Il modello lineare sui tassi tratta l’effetto della pendenza come additivo e produce tassi negativi per [[v1|Unità con previsione negativa]] unità poco inclinate. Per un versante di 0,4 km² con pendenza di 38° su argilliti prevede [[v1|Conteggio previsto per un versante di 0,4 km² con pendenza di 38° su argilliti]] frane, contro [[v0|Conteggio previsto per un versante di 0,4 km² con pendenza di 38° su argilliti]] del modello di Poisson e circa 36 del generatore: la retta sottostima i tassi dove la crescita esponenziale è più rapida, e i residui positivi più grandi cadono sulle unità con conteggio atteso alto.',
            'Ignorando l’area il modello di Poisson prevede lo stesso numero di frane per unità grandi e piccole: il parametro di dispersione sale a [[v2|Parametro di dispersione]] e il conteggio atteso per il versante di 0,4 km² scende a [[v2|Conteggio previsto per un versante di 0,4 km² con pendenza di 38° su argilliti]] frane, perché il modello si riferisce a un’unità di area media, circa 0,33 km². L’offset log(area) trasforma il conteggio in un tasso per km² senza stimare un coefficiente aggiuntivo.',
        ],
        gen=dict(n=180, esp=[0.05, 0.6], cifre_esp=3, x=[10, 40], cifre_x=1, p2=0.45, b0=-1.36, bx=0.136, bg=0.69, k=0,
                 prefisso='V', gruppi=['arenarie', 'argilliti']),
        columns=dict(versante='identificativo dell’unità di versante', frane='numero di frane innescate',
                     area_km2='area dell’unità di versante, km²', pendenza='pendenza media, gradi',
                     litologia='litologia prevalente: arenarie o argilliti'),
        dataset='Campione sintetico di 180 unità di versante con il numero di frane innescate da un nubifragio',
        processing=['Litologia estratta con probabilità 0,45 di argilliti; area uniforme fra 0,05 e 0,6 km² e pendenza uniforme fra 10 e 40 gradi.',
                    'Tasso per km² pari a exp(−1,36 + 0,136·pendenza + 0,69·argilliti); conteggio di Poisson con media pari al tasso per l’area.',
                    'Area arrotondata a 0,001 km² e pendenza a 0,1 gradi.'],
        limits=['Nessuna correlazione spaziale fra unità vicine, nessuna dipendenza dalla pioggia.'],
    ),
}
