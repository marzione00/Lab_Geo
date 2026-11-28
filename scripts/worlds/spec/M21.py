# M21 · Inferenza bayesiana: distribuzioni coniugate, distribuzione a priori dalle unità analoghe, griglia e Metropolis.
CODE = r"""# {{campione}}: per ogni unità {{descr_righe}}; la colonna {{f}} distingue le unità analoghe dalle locali.
d <- observations
stopifnot(all(c("{{y}}", "{{n}}", "{{f}}") %in% names(d)), all(d${{y}} >= 0), all(d${{n}} > 0),
          all(d${{f}} %in% c("{{ana}}", "{{loc}}")), any(d${{f}} == "{{loc}}"), sum(d${{f}} == "{{ana}}") >= 3)
tasso <- "{{tipo}}" == "tasso"
if (!tasso) stopifnot(all(d${{y}} <= d${{n}}))
an <- d[d${{f}} == "{{ana}}", ]
k <- sum(d${{y}}[d${{f}} == "{{loc}}"])
n <- sum(d${{n}}[d${{f}} == "{{loc}}"])

# Distribuzione a priori uniforme, di Jeffreys oppure ricavata dalle unità analoghe con il metodo dei
# momenti: la varianza fra le unità è quella delle stime al netto della varianza media di campionamento, e il
# peso moltiplica entrambi i parametri. La distribuzione a posteriori coniugata somma i dati locali.
r <- an${{y}} / an${{n}}
m <- mean(r)
v <- max(var(r) - mean(if (tasso) m / an${{n}} else m * (1 - m) / an${{n}}), 0.1 * var(r))
if (p$priori == "analoghi") {
  if (tasso) {
    a0 <- m^2 / v
    b0 <- m / v
  } else {
    s <- m * (1 - m) / min(v, 0.9 * m * (1 - m)) - 1
    a0 <- m * s
    b0 <- (1 - m) * s
  }
  a0 <- p$peso * a0
  b0 <- p$peso * b0
} else {
  a0 <- if (p$priori == "uniforme") 1 else 0.5
  b0 <- if (tasso) 0 else a0
}
a1 <- a0 + k
b1 <- b0 + if (tasso) n else n - k
media_esatta <- if (tasso) a1 / b1 else a1 / (a1 + b1)

# Calcolo della distribuzione a posteriori in forma chiusa, su una griglia di 2000 valori oppure con
# l'algoritmo di Metropolis sul logaritmo del tasso o sul logit della proporzione; le stesse grandezze
# derivano poi dalla distribuzione ottenuta: media, intervallo al 95%, probabilità oltre la soglia e
# distribuzione predittiva degli eventi in {{futuro_testo}}.
lpriori <- function(t) (a0 - 1) * log(t) + if (tasso) -b0 * t else (b0 - 1) * log(1 - t)
lverosim <- function(t) k * log(t) + if (tasso) -n * t else (n - k) * log(1 - t)
pred <- function(j, a, b, mm) if (tasso) dnbinom(j, size = a, prob = b / (b + mm)) else
  exp(lchoose(mm, j) + lbeta(j + a, mm - j + b) - lbeta(a, b))
verosim_futuro <- function(j, t) if (tasso) dpois(j, t * {{futuro}}) else dbinom(j, {{futuro}}, t)
jmax <- if (tasso) qnbinom(0.999, size = a1, prob = b1 / (b1 + {{futuro}})) + 1 else {{futuro}}
accettazione <- NA_real_
if (p$metodo == "coniugata") {
  media <- media_esatta
  lim <- if (tasso) qgamma(c(0.025, 0.975), a1, b1) else qbeta(c(0.025, 0.975), a1, b1)
  oltre <- if (tasso) pgamma({{soglia}}, a1, b1, lower.tail = FALSE) else pbeta({{soglia}}, a1, b1, lower.tail = FALSE)
  pf <- pred(0:jmax, a1, b1, {{futuro}})
} else {
  if (p$metodo == "griglia") {
    th <- (seq_len(2000) - 0.5) / 2000 * if (tasso) qgamma(0.99999, a1, b1) * 1.2 else 1
    lp <- lpriori(th) + lverosim(th)
    w <- exp(lp - max(lp))
    w <- w / sum(w)
    cdf <- cumsum(w)
    lim <- th[c(which(cdf >= 0.025)[1], which(cdf >= 0.975)[1])]
  } else {
    da_z <- function(z) if (tasso) exp(z) else plogis(z)
    lz <- function(z) lpriori(da_z(z)) + lverosim(da_z(z)) + if (tasso) z else log(da_z(z) * (1 - da_z(z)))
    passo <- 2.4 * sqrt(if (tasso) 1 / a1 else 1 / a1 + 1 / b1)
    z <- numeric(p$iterazioni)
    z[1] <- if (tasso) log((k + 0.5) / n) else qlogis((k + 0.5) / (n + 1))
    l_att <- lz(z[1])
    acc <- 0
    for (i in 2:p$iterazioni) {
      prop <- z[i - 1] + rnorm(1, 0, passo)
      l_prop <- lz(prop)
      if (log(runif(1)) < l_prop - l_att) {
        z[i] <- prop
        l_att <- l_prop
        acc <- acc + 1
      } else z[i] <- z[i - 1]
    }
    th <- da_z(z[-seq_len(p$iterazioni %/% 10)])
    w <- rep(1 / length(th), length(th))
    lim <- as.numeric(quantile(th, c(0.025, 0.975)))
    accettazione <- acc / (p$iterazioni - 1)
  }
  media <- sum(w * th)
  oltre <- sum(w[th > {{soglia}}])
  pf <- sapply(0:jmax, function(j) sum(w * verosim_futuro(j, th)))
}
pf_puntuale <- verosim_futuro(0:jmax, k / n)
conflitto <- NA_real_
if (p$priori == "analoghi") {
  coda <- if (tasso) c(pnbinom(k - 1, size = a0, prob = b0 / (b0 + n), lower.tail = FALSE),
                       pnbinom(k, size = a0, prob = b0 / (b0 + n))) else
    c(sum(pred(k:n, a0, b0, n)), sum(pred(0:k, a0, b0, n)))
  conflitto <- min(1, 2 * min(coda))
}
metrics <- metric(
  "Unità analoghe" = nrow(an),
  "{{k_label}}" = k,
  "{{n_label}}" = n,
  "Stima di massima verosimiglianza [{{th_u}}]" = f(k / n),
  "Media a priori [{{th_u}}]" = f(if (tasso) a0 / b0 else a0 / (a0 + b0)),
  "Informazione a priori equivalente [{{nu}}]" = f(if (tasso) b0 else a0 + b0),
  "Media a posteriori [{{th_u}}]" = f(media),
  "Limite inferiore al 95%" = f(lim[1]),
  "Limite superiore al 95%" = f(lim[2]),
  "Probabilità a posteriori oltre {{soglia_testo}}" = f(oltre),
  "Probabilità di almeno {{evento}} in {{futuro_testo}}" = f(1 - pf[1]),
  "Stessa probabilità con la stima puntuale" = f(1 - pf_puntuale[1]),
  "Probabilità a priori di un risultato così estremo" = if (is.finite(conflitto) && conflitto < 0.001) "< 0.001" else
    f(conflitto, 2),
  "Scarto dalla media esatta [%]" = f(round(100 * (media - media_esatta) / media_esatta, 3) + 0, 2),
  "Tasso di accettazione" = f(accettazione, 2)
)
data <- data.frame(d, stima = round(d${{y}} / d${{n}}, 5))

# Distribuzioni a priori, verosimiglianza normalizzata e distribuzione a posteriori con l'intervallo al 95%;
# stime delle unità analoghe e dell'unità locale con intervalli di Jeffreys; distribuzione predittiva degli
# eventi in {{futuro_testo}} confrontata con quella della stima puntuale.
dens <- function(x, a, b) if (tasso) dgamma(x, a, b) else dbeta(x, a, b)
qq <- function(q, a, b) if (tasso) qgamma(q, a, b) else qbeta(q, a, b)
propria <- b0 > 0
xmax <- max(qq(0.999, a1, b1), qq(0.999, k + 1, if (tasso) n else n - k + 1),
            if (propria) qq(0.99, a0, b0) else 0)
if (!tasso) xmax <- min(1, xmax)
xs <- seq(xmax / 400, xmax, length.out = 400)
curve <- data.frame(x = rep(xs, 3), y = c(dens(xs, a1, b1), dens(xs, k + 1, if (tasso) n else n - k + 1),
                                          if (propria) dens(xs, a0, b0) else rep(NA, length(xs))),
                    curva = factor(rep(c("A posteriori", "Verosimiglianza normalizzata", "A priori"), each = length(xs)),
                                   c("A priori", "Verosimiglianza normalizzata", "A posteriori")))
ytop <- 1.1 * max(curve$y[curve$x >= 0.03 * xmax], na.rm = TRUE)
area <- data.frame(x = xs[xs >= lim[1] & xs <= lim[2]])
area$y <- dens(area$x, a1, b1)
g1 <- ggplot(curve[!is.na(curve$y), ], aes(x, y, colour = curva)) +
  geom_area(data = area, aes(x, y), inherit.aes = FALSE, fill = "#122D3B", alpha = 0.15)
if (p$metodo == "metropolis") g1 <- g1 + geom_histogram(data = data.frame(x = th), aes(x, after_stat(density)),
                                                        inherit.aes = FALSE, bins = 60, fill = col_geo[3], alpha = 0.35)
g1 <- g1 + geom_line(linewidth = 1.05) + coord_cartesian(ylim = c(0, ytop)) +
  scale_colour_manual(values = c("A priori" = col_geo[1], "Verosimiglianza normalizzata" = col_geo[2],
                                 "A posteriori" = "#122D3B"), drop = FALSE) +
  labs(title = "Dalla distribuzione a priori a quella a posteriori",
       subtitle = paste0("Distribuzione a priori ", c(uniforme = "uniforme", jeffreys = "di Jeffreys",
                                                      analoghi = "dalle unità analoghe")[[p$priori]],
                         if (!propria) ", impropria e non disegnata" else "", " · ",
                         c(coniugata = "forma chiusa", griglia = "griglia", metropolis = "Metropolis")[[p$metodo]],
                         " · area: intervallo al 95%"),
       x = "{{th_asse}}", y = "Densità", colour = NULL)
ints <- function(y, nn) if (tasso) qgamma(c(0.025, 0.975), y + 0.5, nn) else qbeta(c(0.025, 0.975), y + 0.5, nn - y + 0.5)
fo <- data.frame(unita = an${{u}}, stima = r, t(sapply(seq_len(nrow(an)), function(i) ints(an${{y}}[i], an${{n}}[i]))),
                 tipo = "Unità analoghe")
names(fo)[3:4] <- c("inf", "sup")
fo <- fo[order(fo$stima), ]
fo <- rbind(fo, data.frame(unita = "Unità locale: dati", stima = k / n, inf = ints(k, n)[1], sup = ints(k, n)[2],
                           tipo = "Dati locali"),
            data.frame(unita = "Unità locale: a posteriori", stima = media, inf = lim[1], sup = lim[2], tipo = "A posteriori"))
fo$unita <- factor(fo$unita, fo$unita)
g2 <- ggplot(fo, aes(stima, unita, colour = tipo))
if (propria) g2 <- g2 + annotate("rect", xmin = qq(0.025, a0, b0), xmax = qq(0.975, a0, b0), ymin = -Inf, ymax = Inf,
                                 fill = col_geo[1], alpha = 0.12)
g2 <- g2 + geom_errorbar(aes(xmin = inf, xmax = sup), width = 0, orientation = "y") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("Unità analoghe" = col_geo[6], "Dati locali" = col_geo[2], "A posteriori" = "#122D3B")) +
  labs(title = "Unità analoghe e unità locale",
       subtitle = paste("Intervalli di Jeffreys al 95%", if (propria) "· fascia: 95% a priori" else ""),
       x = "{{th_asse}}", y = NULL, colour = NULL)
pr <- data.frame(j = rep(0:jmax, 2), prob = c(pf, pf_puntuale),
                 tipo = factor(rep(c("Predittiva a posteriori", "Stima puntuale"), each = jmax + 1),
                               c("Predittiva a posteriori", "Stima puntuale")))
pr <- pr[pr$j <= max(1, which(cumsum(pf) >= 0.995)[1] - 1, which(cumsum(pf_puntuale) >= 0.995)[1] - 1), ]
g3 <- ggplot(pr, aes(j, prob, fill = tipo)) + geom_col(position = position_dodge(width = 0.8), width = 0.75) +
  scale_fill_manual(values = c("Predittiva a posteriori" = "#122D3B", "Stima puntuale" = col_geo[2])) +
  scale_x_continuous(breaks = function(l) unique(round(pretty(l)))) +
  labs(title = "Eventi attesi in {{futuro_testo}}", subtitle = "Probabilità di ciascun numero di eventi",
       x = "{{pred_asse}}", y = "Probabilità", fill = NULL)
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M21',
    prerequisites=['M04', 'M21'],
    preparation='Teorema di Bayes, distribuzioni di Poisson e binomiale, distribuzioni gamma e beta, media e varianza.',
    formula=r'\begin{gathered}p(\theta\mid y)\propto p(y\mid\theta)\,p(\theta)\\ \theta\sim\mathrm{Gamma}(a,b),\ y\sim\mathrm{Poisson}(\theta T)\ \Rightarrow\ \theta\mid y\sim\mathrm{Gamma}(a+y,\ b+T)\\ \theta\sim\mathrm{Beta}(a,b),\ y\sim\mathrm{Bin}(n,\theta)\ \Rightarrow\ \theta\mid y\sim\mathrm{Beta}(a+y,\ b+n-y)\end{gathered}',
    formulaExplanation='La distribuzione a posteriori è proporzionale al prodotto della verosimiglianza per la distribuzione a priori. Con una distribuzione a priori gamma per un tasso di Poisson, o beta per una proporzione binomiale, la distribuzione a posteriori appartiene alla stessa famiglia: gli eventi si sommano al primo parametro, l’esposizione T o i casi senza evento al secondo. Il secondo parametro della gamma e la somma dei parametri della beta esprimono l’informazione della distribuzione a priori nelle unità dei dati, e la media a posteriori è la media delle due stime, a priori e locale, pesata con le rispettive informazioni.',
    controls=[
        dict(key='priori', type='select', label='Distribuzione a priori', value='analoghi',
             options=[dict(value='uniforme', label='Uniforme'), dict(value='jeffreys', label='Di Jeffreys'), dict(value='analoghi', label='Dalle unità analoghe')]),
        dict(key='peso', type='number', label='Peso delle unità analoghe', value=1, min=0.05, max=1, step=0.05),
        dict(key='metodo', type='select', label='Calcolo della distribuzione a posteriori', value='coniugata',
             options=[dict(value='coniugata', label='Forma chiusa coniugata'), dict(value='griglia', label='Griglia di 2000 valori'), dict(value='metropolis', label='Algoritmo di Metropolis')]),
        dict(key='iterazioni', type='number', label='Iterazioni dell’algoritmo di Metropolis', value=5000, min=500, max=20000, step=500),
    ],
    code=CODE,
    limitations=[
        'Il metodo dei momenti tratta le unità analoghe come scambiabili con l’unità locale: se i processi differiscono, la distribuzione a priori trasferisce un’informazione errata, e la probabilità a priori di un risultato così estremo aiuta a riconoscerlo.',
        'La distribuzione a priori ricavata dalle analoghe ignora l’incertezza sui propri parametri; un modello gerarchico stima insieme la distribuzione fra le unità e il parametro locale.',
        'Il tasso è supposto costante nel tempo e la proporzione uguale per tutte le prove: eventi raggruppati nel tempo o nello spazio allargano la distribuzione predittiva.',
    ],
    sources=[dict(label='Box 1980 · Sampling and Bayes’ inference in scientific modelling and robustness, Journal of the Royal Statistical Society A 143', url='https://doi.org/10.2307/2982063'),
             dict(label='Ibrahim e Chen 2000 · Power prior distributions for regression models, Statistical Science 15', url='https://doi.org/10.1214/ss/1009212673')],
    seed_help='Il seme fissa i numeri casuali dell’algoritmo di Metropolis; con la forma chiusa e con la griglia i risultati restano invariati.',
    reading='Dati locali: [[{{k_label}}]] su [[{{n_label}}]], con stima di massima verosimiglianza [[Stima di massima verosimiglianza [{{th_u}}]]]; unità analoghe: [[Unità analoghe]]. Distribuzione a priori: [[o.priori]], con peso [[p.peso]], media [[Media a priori [{{th_u}}]]] e informazione equivalente a [[Informazione a priori equivalente [{{nu}}]]] {{nu}}. Calcolo: [[o.metodo]]. Media a posteriori: [[Media a posteriori [{{th_u}}]]], con intervallo al 95% da [[Limite inferiore al 95%]] a [[Limite superiore al 95%]]; probabilità a posteriori oltre {{soglia_testo}}: [[Probabilità a posteriori oltre {{soglia_testo}}]]. Probabilità di almeno {{evento}} in {{futuro_testo}}: [[Probabilità di almeno {{evento}} in {{futuro_testo}}]], contro [[Stessa probabilità con la stima puntuale]] con la stima puntuale. Probabilità a priori di un risultato così estremo: [[Probabilità a priori di un risultato così estremo]]; scarto dalla media esatta: [[Scarto dalla media esatta [%]]]%; tasso di accettazione: [[Tasso di accettazione]].',
    variants=[],
    guide=dict(
        introduction='Con pochi eventi la stima locale di un tasso o di una proporzione è molto incerta. La soluzione costruisce una distribuzione a priori uniforme, di Jeffreys o ricavata da unità analoghe, la aggiorna con i dati locali in forma chiusa, su una griglia o con l’algoritmo di Metropolis, controlla con la distribuzione predittiva a priori se dati e analoghe sono compatibili e calcola la probabilità di nuovi eventi tenendo conto dell’incertezza sul parametro.',
        hints=[
            'Quanti eventi, o quante prove, vale una distribuzione a priori gamma o beta con parametri noti?',
            'Che cosa cambia fra la probabilità di un nuovo evento calcolata con la stima puntuale e quella calcolata con la distribuzione predittiva?',
            'Come si riconosce che i dati locali sono improbabili sotto la distribuzione a priori scelta?',
        ],
        stages=[
            dict(title='Separare unità analoghe e locali', blocks=[0],
                 explanation='Il codice verifica colonne, conteggi non negativi ed esposizioni positive, controlla che per le proporzioni gli eventi non superino le prove e separa le unità analoghe dalle locali, sommando eventi ed esposizioni di queste ultime.',
                 observe='Le unità analoghe sono [[v0|Unità analoghe]].'),
            dict(title='Costruire la distribuzione a priori', blocks=[1],
                 explanation='Con le unità analoghe il codice calcola media e varianza delle stime, sottrae la varianza attesa per il solo campionamento e ricava i parametri della gamma o della beta con il metodo dei momenti; il peso li moltiplica entrambi, conservando la media e riducendo l’informazione, in analogia con la distribuzione a priori a potenza di J. G. Ibrahim e M.-H. Chen. La distribuzione uniforme e quella di Jeffreys contengono pochissima informazione. I parametri a posteriori si ottengono sommando eventi ed esposizione.',
                 observe='Con i parametri iniziali la distribuzione a priori ha media [[v0|Media a priori [{{th_u}}]]] e informazione equivalente a [[v0|Informazione a priori equivalente [{{nu}}]]] {{nu}}.'),
            dict(title='Calcolare la distribuzione a posteriori e la predittiva', blocks=[2],
                 explanation='In forma chiusa media e quantili derivano dalla gamma o dalla beta. La griglia valuta distribuzione a priori per verosimiglianza su 2000 valori e normalizza; l’algoritmo di Metropolis propone passi casuali sul logaritmo del tasso o sul logit della proporzione, li accetta con la probabilità data dal rapporto delle densità e scarta il primo decimo della catena. La distribuzione predittiva è binomiale negativa per i tassi e beta-binomiale per le proporzioni. La stessa distribuzione, calcolata con la distribuzione a priori al posto di quella a posteriori, dà la probabilità di un risultato almeno così lontano dal centro, secondo l’idea di controllo predittivo di G. E. P. Box.',
                 observe='Con i parametri iniziali la media a posteriori vale [[v0|Media a posteriori [{{th_u}}]]].'),
            dict(title='Rappresentare distribuzioni e predizioni', blocks=[3],
                 explanation='Il primo grafico sovrappone distribuzione a priori, verosimiglianza normalizzata e distribuzione a posteriori, con l’area dell’intervallo al 95% e, con l’algoritmo di Metropolis, l’istogramma dei campioni. Il secondo confronta le stime delle unità analoghe con i dati locali e con la distribuzione a posteriori. Il terzo mette a confronto la distribuzione predittiva con quella che si otterrebbe trattando la stima puntuale come valore esatto.',
                 observe='La distribuzione a posteriori cade fra la distribuzione a priori e la verosimiglianza, più vicina a quella con più informazione.'),
        ],
        interpretation=[],
        alternatives=[
            'Un modello gerarchico stima insieme le unità analoghe e quella locale, per esempio con i pacchetti brms o rstanarm, e propaga l’incertezza sui parametri della distribuzione fra le unità.',
            'La distribuzione a priori a potenza di Ibrahim e Chen pesa direttamente la verosimiglianza dei dati storici con un esponente fra 0 e 1, che può anche essere stimato.',
            'Gli intervalli di Clopper-Pearson e quelli esatti per un tasso di Poisson danno limiti frequentisti anche con zero eventi.',
        ],
        pitfalls=[
            'Usare la stima puntuale per prevedere nuovi eventi: con pochi dati la distribuzione predittiva è più larga e, con zero eventi osservati, assegna una probabilità positiva a eventi futuri.',
            'Scegliere una distribuzione a priori informativa senza controllare che i dati locali siano compatibili con essa.',
            'Usare poche iterazioni dell’algoritmo di Metropolis e leggere code e quantili estremi come se fossero esatti.',
        ],
    ),
)

F = dict(f='fonte', ana='analogo', loc='locale')

WORLDS = {
    'M21-b': dict(
        planet='Pistis b', family='temperate', seed=21055,
        title='Le piene storiche di una città fluviale di Pistis b',
        question='Qual è la probabilità che nei prossimi 30 anni una piena superi il segno di riferimento di una città di Pistis b, se il suo archivio ne registra due in 150 anni?',
        narrative=[
            'Gli archivi di una città fluviale di Pistis b coprono 150 anni e registrano due piene oltre un segno di riferimento inciso sul ponte. Gli archivi di altre 12 città della regione, lunghi da 100 a 400 anni, riportano il numero di piene oltre segni equivalenti.',
            'D. S. Reis e J. R. Stedinger osservano che i dati di un solo sito bastano di rado a stimare con precisione le piene rare, e mostrano come l’informazione storica e regionale entri in un’analisi bayesiana calcolata con metodi Monte Carlo a catena di Markov. Nel generatore i tassi delle città seguono una distribuzione gamma con media 0,02 piene all’anno e forma 3, e anche la città locale ha un tasso di 0,02 piene all’anno.',
            'L’indagine confronta le distribuzioni a priori uniforme, di Jeffreys e dalle analoghe, la probabilità predittiva con quella della stima puntuale e il calcolo con l’algoritmo di Metropolis al variare delle iterazioni.',
        ],
        steps=[
            'Leggi media a posteriori e probabilità di almeno una piena in 30 anni con la distribuzione a priori dalle analoghe.',
            'Passa alle distribuzioni a priori uniforme e di Jeffreys e confronta la probabilità predittiva.',
            'Passa all’algoritmo di Metropolis con 500 e con 20000 iterazioni e confronta i limiti dell’intervallo.',
        ],
        limitations=['Campione sintetico: gli archivi reali sono spesso incompleti nei secoli più antichi, e la soglia oltre la quale una piena viene annotata può cambiare nel tempo.'],
        sources=[dict(label='Reis e Stedinger 2005 · Bayesian MCMC flood frequency analysis with historical information, Journal of Hydrology 313', url='https://doi.org/10.1016/j.jhydrol.2005.02.028')],
        names=dict(F, campione='Piene oltre il segno di riferimento negli archivi storici delle città fluviali',
                   descr_righe='il numero di piene oltre il segno di riferimento e gli anni coperti dall’archivio', u='citta',
                   y='piene', n='anni_archivio', tipo='tasso', k_label='Piene nell’archivio locale', n_label='Anni dell’archivio locale',
                   th_u='piene/anno', nu='anni', soglia='0.03', soglia_testo='0,03 piene/anno', futuro='30', futuro_testo='30 anni',
                   evento='una piena', th_asse='Tasso di piene [piene/anno]', pred_asse='Piene nei prossimi 30 anni'),
        variants=[dict(priori='uniforme'), dict(priori='jeffreys'), dict(metodo='metropolis', iterazioni=500), dict(metodo='metropolis', iterazioni=20000)],
        observe={'3': 'Nel primo grafico distribuzione a priori e verosimiglianza hanno forme simili e la distribuzione a posteriori, più stretta, cade fra le due; nel secondo le città analoghe coprono tassi da 0 a circa 0,06 piene all’anno e i dati locali stanno nella fascia a priori; nel terzo la distribuzione predittiva assegna a una o più piene una probabilità maggiore di quella della stima puntuale.'},
        interpretation=[
            'Con la distribuzione a priori dalle analoghe, di media [[v0|Media a priori [piene/anno]]] piene all’anno e informazione equivalente a [[v0|Informazione a priori equivalente [anni]]] anni di archivio, la media a posteriori vale [[v0|Media a posteriori [piene/anno]]] piene all’anno, fra la stima locale di [[v0|Stima di massima verosimiglianza [piene/anno]]] e la media delle analoghe, con intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]]. La probabilità di almeno una piena in 30 anni vale [[v0|Probabilità di almeno una piena in 30 anni]], contro [[v0|Stessa probabilità con la stima puntuale]] con la stima puntuale: la distribuzione predittiva tiene conto dell’incertezza sul tasso e assegna più probabilità ai periodi con più piene.',
            'Con due soli eventi la scelta della distribuzione a priori pesa: la media a posteriori vale [[v1|Media a posteriori [piene/anno]]] con la distribuzione uniforme e [[v2|Media a posteriori [piene/anno]]] con quella di Jeffreys, e la probabilità di almeno una piena in 30 anni [[v1|Probabilità di almeno una piena in 30 anni]] e [[v2|Probabilità di almeno una piena in 30 anni]]. La distribuzione uniforme sul tasso equivale ad aggiungere un evento ai dati e quella di Jeffreys mezzo evento; le analoghe aggiungono [[v0|Informazione a priori equivalente [anni]]] anni di osservazioni regionali con una media vicina al valore del generatore.',
            'Con l’algoritmo di Metropolis e 500 iterazioni lo scarto dalla media esatta vale [[v3|Scarto dalla media esatta [%]]]% e l’intervallo va da [[v3|Limite inferiore al 95%]] a [[v3|Limite superiore al 95%]], contro i limiti esatti [[v0|Limite inferiore al 95%]] e [[v0|Limite superiore al 95%]]; con 20000 iterazioni i limiti diventano [[v4|Limite inferiore al 95%]] e [[v4|Limite superiore al 95%]]. Il tasso di accettazione, [[v4|Tasso di accettazione]], è vicino al valore 0,44 che A. Gelman, G. O. Roberts e W. R. Gilks indicano come il più efficiente in una dimensione; i quantili estremi richiedono comunque molte più iterazioni della media.',
        ],
        gen=dict(tipo='tasso', n_analoghi=12, esp=[100, 400], cifre=0, media=0.02, forma=3, esp_locale=[150], theta_locale=0.02,
                 prefisso='C', prefisso_locale='L', fonti=['analogo', 'locale']),
        columns=dict(citta='identificativo della città', piene='numero di piene oltre il segno di riferimento',
                     anni_archivio='anni coperti dall’archivio', fonte='fonte: analogo o locale'),
        dataset='Campione sintetico degli archivi di piena di 12 città analoghe e di una città locale',
        processing=['Tassi delle città analoghe estratti da una gamma con media 0,02 piene all’anno e forma 3; durata degli archivi uniforme fra 100 e 400 anni, arrotondata all’anno.',
                    'Numero di piene di Poisson con media pari al tasso per la durata; città locale con tasso 0,02 e archivio di 150 anni.',
                    'Righe in ordine casuale.'],
        limits=['Tassi costanti nel tempo, archivi completi.'],
    ),
    'M21-c': dict(
        planet='Pistis c', family='ocean', seed=21031,
        title='Grandi terremoti registrati dalle torbiditi lungo il margine di Pistis c',
        question='Con quale frequenza un segmento del margine di subduzione di Pistis c produce grandi terremoti, se le sue torbiditi sono molto più frequenti di quelle dei segmenti analoghi?',
        narrative=[
            'Le carote prelevate nei canyon sottomarini di un segmento del margine di subduzione di Pistis c contengono 13 torbiditi attribuite a grandi terremoti in 4800 anni. Per altri 12 segmenti, di questo margine e di margini simili, sono disponibili registri lunghi da 3 a 10 mila anni.',
            'C. Goldfinger e colleghi hanno ricostruito con le torbiditi 10 000 anni di storia sismica del margine della Cascadia: 19 o 20 rotture estese a quasi tutto il margine e altre rotture, da 18 a 20, limitate alla parte meridionale, che ha quindi eventi più frequenti. Nel generatore i tassi dei segmenti analoghi seguono una distribuzione gamma con media 0,5 eventi ogni mille anni e forma 8, mentre il segmento locale ha un tasso di 2,4 eventi ogni mille anni.',
            'L’indagine combina il registro locale con la distribuzione a priori dei segmenti analoghi, verifica la compatibilità fra le due fonti e valuta come cambia la stima riducendo il peso delle analoghe.',
        ],
        steps=[
            'Leggi media a posteriori e probabilità a priori di un risultato così estremo con peso 1.',
            'Riduci il peso delle analoghe a 0,3 e a 0,1 e confronta media e probabilità predittiva.',
            'Passa alla distribuzione a priori di Jeffreys e confronta con la stima locale.',
        ],
        limitations=['Campione sintetico: nei registri reali l’attribuzione delle torbiditi ai terremoti richiede correlazioni fra canyon diversi, e gli intervalli fra eventi possono essere irregolari.'],
        sources=[dict(label='Goldfinger e colleghi 2012 · Turbidite event history: methods and implications for Holocene paleoseismicity of the Cascadia subduction zone, USGS Professional Paper 1661-F', url='https://doi.org/10.3133/pp1661F')],
        names=dict(F, campione='Torbiditi attribuite a grandi terremoti nelle carote dei segmenti di margine',
                   descr_righe='il numero di torbiditi sismiche e la durata del registro in migliaia di anni', u='segmento',
                   y='torbiditi', n='durata_ka', tipo='tasso', k_label='Torbiditi nel segmento locale', n_label='Durata del registro locale [ka]',
                   th_u='eventi/ka', nu='ka', soglia='1', soglia_testo='1 evento/ka', futuro='0.1', futuro_testo='100 anni',
                   evento='un grande terremoto', th_asse='Tasso di eventi [eventi/ka]', pred_asse='Eventi nei prossimi 100 anni'),
        variants=[dict(peso=0.1), dict(priori='jeffreys'), dict(peso=0.3)],
        observe={'3': 'Nel primo grafico la distribuzione a priori e la verosimiglianza quasi non si sovrappongono, e la distribuzione a posteriori cade fra le due, lontana da entrambe; nel secondo i dati locali stanno a destra di tutti i segmenti analoghi e fuori dalla fascia a priori.'},
        interpretation=[
            'Con peso 1 la distribuzione a priori dei segmenti analoghi ha media [[v0|Media a priori [eventi/ka]]] eventi ogni mille anni e vale quanto [[v0|Informazione a priori equivalente [ka]]] mila anni di registro, più del registro locale; la media a posteriori, [[v0|Media a posteriori [eventi/ka]]] eventi ogni mille anni, è circa la metà della stima locale, [[v0|Stima di massima verosimiglianza [eventi/ka]]]. La probabilità a priori di un risultato così estremo vale però [[v0|Probabilità a priori di un risultato così estremo]]: 13 torbiditi in 4800 anni sono quasi incompatibili con la distribuzione delle analoghe, e la media a posteriori risulta lontana sia dalla stima locale sia dal valore di 2,4 del generatore.',
            'Riducendo il peso a 0,3 la media a posteriori sale a [[v3|Media a posteriori [eventi/ka]]] e con peso 0,1 a [[v1|Media a posteriori [eventi/ka]]], vicina al valore del generatore, mentre la probabilità a priori di un risultato così estremo sale a [[v3|Probabilità a priori di un risultato così estremo]] e [[v1|Probabilità a priori di un risultato così estremo]]. La probabilità di almeno un grande terremoto in 100 anni passa da [[v0|Probabilità di almeno un grande terremoto in 100 anni]] con peso 1 a [[v1|Probabilità di almeno un grande terremoto in 100 anni]] con peso 0,1: una distribuzione a priori in conflitto con i dati riduce di circa il 40% la stima della pericolosità.',
            'Con la distribuzione a priori di Jeffreys la media a posteriori, [[v2|Media a posteriori [eventi/ka]]], e l’intervallo al 95%, da [[v2|Limite inferiore al 95%]] a [[v2|Limite superiore al 95%]], dipendono quasi soltanto dal registro locale. Come nella Cascadia, segmenti dello stesso margine possono avere frequenze diverse: la scambiabilità con le analoghe va verificata prima di usarle, e un modello gerarchico può stimare quanto il segmento locale si discosti dagli altri.',
        ],
        gen=dict(tipo='tasso', n_analoghi=12, esp=[3, 10], cifre=2, media=0.5, forma=8, esp_locale=[4.8], theta_locale=2.4,
                 prefisso='S', prefisso_locale='L', fonti=['analogo', 'locale']),
        columns=dict(segmento='identificativo del segmento di margine', torbiditi='numero di torbiditi attribuite a grandi terremoti',
                     durata_ka='durata del registro, migliaia di anni (ka)', fonte='fonte: analogo o locale'),
        dataset='Campione sintetico dei registri di torbiditi di 12 segmenti analoghi e di un segmento locale',
        processing=['Tassi dei segmenti analoghi estratti da una gamma con media 0,5 eventi ogni mille anni e forma 8; durata dei registri uniforme fra 3 e 10 ka, arrotondata a 0,01 ka.',
                    'Numero di torbiditi di Poisson con media pari al tasso per la durata; segmento locale con tasso 2,4 eventi ogni mille anni e registro di 4,8 ka.',
                    'Righe in ordine casuale.'],
        limits=['Tassi costanti nel tempo, ogni terremoto registrato da una torbidite.'],
    ),
    'M21-d': dict(
        planet='Pistis d', family='forest', seed=21084,
        title='Cicatrici da caduta massi negli alberi di un bosco di Pistis d',
        question='Quale frazione degli alberi di un bosco di versante di Pistis d porta cicatrici da caduta massi, se ne sono stati campionati soltanto 12?',
        narrative=[
            'Su un versante boscato sotto una parete rocciosa di Pistis d sono stati campionati 12 alberi, e 6 mostrano negli anelli di accrescimento cicatrici da impatto di massi degli ultimi 50 anni. Per 16 boschi analoghi della stessa valle, con un numero di alberi campionati da 15 a 40, è nota la stessa frazione.',
            'M. Stoffel ricorda che sui versanti boscati l’analisi degli anelli fornisce dati annuali sull’attività di caduta massi per lunghi periodi, dove gli archivi storici sono scarsi. Nel generatore le frazioni dei boschi analoghi seguono una distribuzione beta con media 0,2 e concentrazione 60, e il bosco locale ha una frazione vera di 0,22, simile a quella degli altri.',
            'L’indagine confronta la stima locale con la distribuzione a posteriori ottenuta con le analoghe, valuta il ruolo del peso e verifica che griglia e algoritmo di Metropolis riproducano la forma chiusa.',
        ],
        steps=[
            'Confronta stima di massima verosimiglianza e media a posteriori con la distribuzione a priori dalle analoghe.',
            'Passa alla distribuzione uniforme e al peso 0,25 e confronta le medie a posteriori.',
            'Passa alla griglia e all’algoritmo di Metropolis e confronta con la forma chiusa.',
        ],
        limitations=['Campione sintetico: negli studi reali la probabilità che un impatto lasci una cicatrice visibile dipende da specie, diametro e posizione dell’albero.'],
        sources=[dict(label='Stoffel 2006 · A review of studies dealing with tree rings and rockfall activity: the role of dendrogeomorphology in natural hazard research, Natural Hazards 39', url='https://doi.org/10.1007/s11069-005-2961-z')],
        names=dict(F, campione='Alberi con cicatrici da caduta massi nei boschi di versante',
                   descr_righe='il numero di alberi con cicatrici da caduta massi negli ultimi 50 anni e il numero di alberi campionati', u='bosco',
                   y='alberi_con_cicatrici', n='alberi_campionati', tipo='proporzione', k_label='Alberi con cicatrici nel bosco locale',
                   n_label='Alberi campionati nel bosco locale', th_u='frazione', nu='alberi', soglia='0.3', soglia_testo='una frazione di 0,3',
                   futuro='5', futuro_testo='5 nuovi alberi', evento='un albero con cicatrici', th_asse='Frazione di alberi con cicatrici',
                   pred_asse='Alberi con cicatrici fra 5 nuovi alberi'),
        variants=[dict(priori='uniforme'), dict(peso=0.25), dict(metodo='griglia'), dict(metodo='metropolis')],
        observe={'3': 'Nel primo grafico la distribuzione a posteriori sta fra la distribuzione a priori e la verosimiglianza, più vicina alla prima; nel secondo i dati locali superano tutti i boschi analoghi e la media a posteriori rientra nella fascia a priori; nel terzo la distribuzione predittiva concentra la probabilità su uno o due alberi, quella della stima puntuale su due o tre.'},
        interpretation=[
            'La stima locale vale [[v0|Stima di massima verosimiglianza [frazione]]], mentre la distribuzione a priori dei boschi analoghi ha media [[v0|Media a priori [frazione]]] e vale quanto [[v0|Informazione a priori equivalente [alberi]]] alberi, quasi il triplo dei 12 campionati. La media a posteriori, [[v0|Media a posteriori [frazione]]], è la media delle due stime pesata con queste informazioni, e l’intervallo al 95% va da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]]; la probabilità a priori di un risultato così estremo, [[v0|Probabilità a priori di un risultato così estremo]], indica un risultato alto e ancora compatibile con le analoghe.',
            'Con la distribuzione uniforme la media a posteriori vale [[v1|Media a posteriori [frazione]]], uguale alla stima locale, e con peso 0,25 vale [[v2|Media a posteriori [frazione]]]. Il generatore assegna al bosco locale una frazione di 0,22: le analoghe avvicinano la stima al valore vero, perché qui il bosco locale è simile agli altri e i 6 alberi su 12 derivano in parte dal caso. La probabilità a posteriori di superare 0,3 passa da [[v1|Probabilità a posteriori oltre una frazione di 0,3]] con la distribuzione uniforme a [[v0|Probabilità a posteriori oltre una frazione di 0,3]] con le analoghe.',
            'La griglia riproduce la forma chiusa, con media [[v3|Media a posteriori [frazione]]] e limiti [[v3|Limite inferiore al 95%]] e [[v3|Limite superiore al 95%]]. L’algoritmo di Metropolis con 5000 iterazioni dà una media di [[v4|Media a posteriori [frazione]]], con uno scarto dalla forma chiusa pari a [[v4|Scarto dalla media esatta [%]]]% e un tasso di accettazione di [[v4|Tasso di accettazione]]: il passo proporzionale a 2,4 deviazioni standard segue la regola di A. Gelman, G. O. Roberts e W. R. Gilks per una dimensione.',
        ],
        gen=dict(tipo='proporzione', n_analoghi=16, esp=[15, 40], cifre=0, media=0.2, conc=60, esp_locale=[12], theta_locale=0.22,
                 prefisso='B', prefisso_locale='L', fonti=['analogo', 'locale']),
        columns=dict(bosco='identificativo del bosco', alberi_con_cicatrici='alberi con cicatrici da caduta massi negli ultimi 50 anni',
                     alberi_campionati='alberi campionati', fonte='fonte: analogo o locale'),
        dataset='Campione sintetico di 16 boschi analoghi e di un bosco locale con alberi segnati dalla caduta massi',
        processing=['Frazioni dei boschi analoghi estratte da una beta con media 0,2 e concentrazione 60; alberi campionati uniformi fra 15 e 40, arrotondati all’unità.',
                    'Alberi con cicatrici binomiali; bosco locale con frazione 0,22 e 12 alberi campionati.',
                    'Righe in ordine casuale.'],
        limits=['Ogni impatto lascia una cicatrice visibile, alberi indipendenti.'],
    ),
    'M21-f': dict(
        planet='Pistis f', family='swamp', seed=21068,
        title='Arsenico nei pozzi di un villaggio della piana di Pistis f',
        question='Se nessuno dei nove pozzi analizzati in un villaggio della piana di Pistis f supera 50 µg/L di arsenico, quanto è probabile che un nuovo pozzo superi questa soglia?',
        narrative=[
            'In un villaggio della piana deltizia di Pistis f sono stati analizzati 9 pozzi per l’arsenico, e nessuno supera 50 µg/L. Per 14 villaggi analoghi della stessa piana, con un numero di pozzi analizzati da 20 a 80, è noto il numero di pozzi oltre la soglia.',
            'A. van Geen e colleghi hanno analizzato 6000 pozzi in 25 km² del Bangladesh: la frazione oltre 50 µg/L, la norma nazionale per l’acqua potabile, varia con la profondità dal 25% fra 8 e 10 m al 75% fra 15 e 30 m e scende sotto il 10% a 90 m, per cui villaggi vicini possono differire molto. J. A. Hanley e A. Lippman-Hand hanno ricordato che zero eventi in n prove sono compatibili, con confidenza del 95%, con frequenze fino a circa 3/n. Nel generatore le frazioni dei villaggi analoghi seguono una distribuzione beta con media 0,35 e concentrazione 4, e il villaggio locale ha una frazione vera di 0,05.',
            'L’indagine confronta le distribuzioni a priori uniforme, di Jeffreys e dalle analoghe e calcola la probabilità che almeno uno di 10 nuovi pozzi superi la soglia.',
        ],
        steps=[
            'Leggi la stima di massima verosimiglianza e la probabilità calcolata con la stima puntuale.',
            'Confronta media e limite superiore a posteriori con le tre distribuzioni a priori.',
            'Riduci il peso delle analoghe a 0,25 e confronta la probabilità per 10 nuovi pozzi.',
        ],
        limitations=['Campione sintetico: nei villaggi reali la frazione di pozzi contaminati dipende dalla profondità dei pozzi, qui assente.'],
        sources=[dict(label='van Geen e colleghi 2003 · Spatial variability of arsenic in 6000 tube wells in a 25 km² area of Bangladesh, Water Resources Research 39', url='https://doi.org/10.1029/2002WR001617'),
                 dict(label='Hanley e Lippman-Hand 1983 · If nothing goes wrong, is everything all right?, JAMA 249', url='https://doi.org/10.1001/jama.1983.03330370053031')],
        names=dict(F, campione='Pozzi analizzati per l’arsenico nei villaggi della piana',
                   descr_righe='il numero di pozzi oltre 50 µg/L di arsenico e il numero di pozzi analizzati', u='villaggio',
                   y='pozzi_oltre_50', n='pozzi_analizzati', tipo='proporzione', k_label='Pozzi oltre 50 µg/L nel villaggio',
                   n_label='Pozzi analizzati nel villaggio', th_u='frazione', nu='pozzi', soglia='0.1', soglia_testo='una frazione di 0,1',
                   futuro='10', futuro_testo='10 nuovi pozzi', evento='un pozzo oltre 50 µg/L', th_asse='Frazione di pozzi oltre 50 µg/L',
                   pred_asse='Pozzi oltre 50 µg/L fra 10 nuovi pozzi'),
        variants=[dict(priori='uniforme'), dict(priori='jeffreys'), dict(peso=0.25)],
        observe={'3': 'Nel primo grafico la verosimiglianza decresce da zero, la distribuzione a posteriori ha il massimo vicino a 0,03 e la distribuzione a priori è larga; nel secondo i villaggi analoghi coprono frazioni da circa 0,05 a oltre 0,7 e il villaggio locale ha la stima più bassa; nel terzo la stima puntuale assegna probabilità 1 all’assenza di pozzi oltre la soglia.'},
        interpretation=[
            'La stima di massima verosimiglianza vale 0, e con essa la probabilità che almeno uno di 10 nuovi pozzi superi la soglia risulta [[v0|Stessa probabilità con la stima puntuale]]. Nove pozzi senza superamenti sono però compatibili con frazioni ben diverse da zero: la regola del tre di Hanley e Lippman-Hand dà un limite superiore di circa 3/9 = 0,33, e con la distribuzione a priori uniforme il limite superiore a posteriori al 95% vale [[v1|Limite superiore al 95%]].',
            'La media a posteriori vale [[v1|Media a posteriori [frazione]]] con la distribuzione a priori uniforme, [[v2|Media a posteriori [frazione]]] con quella di Jeffreys e [[v0|Media a posteriori [frazione]]] con le analoghe, che hanno media [[v0|Media a priori [frazione]]] e valgono appena [[v0|Informazione a priori equivalente [pozzi]]] pozzi, perché i villaggi differiscono molto fra loro. La probabilità che almeno uno di 10 nuovi pozzi superi la soglia vale rispettivamente [[v1|Probabilità di almeno un pozzo oltre 50 µg/L in 10 nuovi pozzi]], [[v2|Probabilità di almeno un pozzo oltre 50 µg/L in 10 nuovi pozzi]] e [[v0|Probabilità di almeno un pozzo oltre 50 µg/L in 10 nuovi pozzi]]: con zero eventi la distribuzione a priori decide gran parte della risposta.',
            'Con peso 0,25 le analoghe valgono circa un pozzo, la media a posteriori scende a [[v3|Media a posteriori [frazione]]] e la probabilità per 10 nuovi pozzi a [[v3|Probabilità di almeno un pozzo oltre 50 µg/L in 10 nuovi pozzi]]. Con la sua frazione di 0,05 il generatore implica una probabilità di 0,40: nessuna scelta la individua con precisione, perché nove pozzi senza superamenti contengono poca informazione, e la distribuzione a priori adottata va dichiarata insieme al risultato.',
        ],
        gen=dict(tipo='proporzione', n_analoghi=14, esp=[20, 80], cifre=0, media=0.35, conc=4, esp_locale=[9], theta_locale=0.05,
                 prefisso='V', prefisso_locale='L', fonti=['analogo', 'locale']),
        columns=dict(villaggio='identificativo del villaggio', pozzi_oltre_50='pozzi con arsenico oltre 50 µg/L',
                     pozzi_analizzati='pozzi analizzati', fonte='fonte: analogo o locale'),
        dataset='Campione sintetico di 14 villaggi analoghi e di un villaggio locale con i pozzi analizzati per l’arsenico',
        processing=['Frazioni dei villaggi analoghi estratte da una beta con media 0,35 e concentrazione 4; pozzi analizzati uniformi fra 20 e 80, arrotondati all’unità.',
                    'Pozzi oltre la soglia binomiali; villaggio locale con frazione 0,05 e 9 pozzi analizzati.',
                    'Righe in ordine casuale.'],
        limits=['Pozzi indipendenti, nessuna dipendenza dalla profondità.'],
    ),
}
