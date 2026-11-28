# M11 · Statistica spaziale: indice di Moran, semivariogramma, IDW con validazione per siti o per blocchi.
CODE = r"""# {{oggetti}}: coordinate {{est}} e {{nord}} in {{ul}} e valore {{var}}. Con la tendenza rimossa l'analisi usa i
# residui di una regressione lineare sulle coordinate; nelle previsioni la tendenza viene aggiunta di nuovo.
d <- data.frame(x = observations${{est}}, y = observations${{nord}}, z = observations${{var}})
stopifnot(!anyNA(d), !any(duplicated(d[, c("x", "y")])))
n <- nrow(d)
piano <- lm(z ~ x + y, data = d)
d$r <- if (p$tendenza == "rimossa") residuals(piano) else d$z - mean(d$z)
D <- as.matrix(dist(d[, c("x", "y")]))

# Indice di Moran con pesi binari verso i k siti più vicini, resi simmetrici. Il test di permutazione
# rimescola i valori sui siti con la geometria fissa: 499 permutazioni danno la distribuzione di riferimento.
W <- t(apply(D, 1, function(riga) replace(numeric(n), order(riga)[2:(p$k + 1)], 1)))
W <- pmax(W, t(W))
moran <- function(v) { v <- v - mean(v); n / sum(W) * sum(W * outer(v, v)) / sum(v^2) }
I <- moran(d$r)
permutati <- replicate(499, moran(sample(d$r)))
p_moran <- (1 + sum(permutati >= I)) / 500

# Semivariogramma empirico: semidifferenze quadratiche delle coppie raggruppate in 12 classi di distanza fino
# a metà della distanza massima. Modello esponenziale con pepita, contributo e range pratico, stimato ai minimi
# quadrati pesati per il numero di coppie di ogni classe; parscale porta i tre parametri su scale confrontabili.
coppie <- which(upper.tri(D), arr.ind = TRUE)
h <- D[coppie]
g <- 0.5 * (d$r[coppie[, 1]] - d$r[coppie[, 2]])^2
limite <- max(h) / 2
classe <- cut(h, seq(0, limite, length.out = 13))
vario <- data.frame(h = tapply(h, classe, mean), gamma = tapply(g, classe, mean),
                    coppie = as.vector(table(classe)))
vario <- vario[vario$coppie > 0, ]
esponenziale <- function(q, h) q[1] + q[2] * (1 - exp(-3 * h / q[3]))
scarto <- function(q) sum(vario$coppie * (vario$gamma - esponenziale(q, vario$h))^2)
alto <- max(vario$gamma)
fit <- optim(c(min(vario$gamma) / 2, alto / 2, limite / 2), scarto, method = "L-BFGS-B",
             lower = c(0, alto * 1e-6, limite / 50), upper = c(alto, 3 * alto, 3 * limite),
             control = list(parscale = c(alto, alto, limite)))
pepita <- fit$par[1]
soglia <- fit$par[1] + fit$par[2]

# Validazione: si escludono a turno un sito oppure un blocco di una griglia 4 x 4, si prevedono i siti
# esclusi con IDW di esponente p dai siti rimasti e si confronta l'errore con quello della loro media.
gruppo <- if (p$validazione == "singola") seq_len(n) else
  interaction(cut(d$x, 4), cut(d$y, 4), drop = TRUE)
prevedi <- function(dentro, nuovi) {
  base <- if (p$tendenza == "rimossa") lm(z ~ x + y, data = dentro) else NULL
  res <- if (is.null(base)) dentro$z else residuals(base)
  tend <- if (is.null(base)) 0 else predict(base, nuovi)
  tend + idw(as.matrix(dentro[, c("x", "y")]), res, as.matrix(nuovi[, c("x", "y")]), p$potenza)
}
prev <- media <- numeric(n)
for (b in unique(gruppo)) {
  fuori <- gruppo == b
  prev[fuori] <- prevedi(d[!fuori, ], d[fuori, ])
  media[fuori] <- mean(d$z[!fuori])
}
rmse <- function(e) sqrt(mean(e^2))
metrics <- metric(
  "Siti" = n,
  "Indice di Moran" = f(I),
  "p del test di permutazione" = f(p_moran, 2),
  "Pepita [{{u2}}]" = f(pepita),
  "Soglia [{{u2}}]" = f(soglia),
  "Quota della pepita [%]" = f(100 * pepita / soglia),
  "Range pratico [{{ul}}]" = f(fit$par[3]),
  "Gruppi di validazione" = length(unique(gruppo)),
  "RMSE di IDW [{{u}}]" = f(rmse(prev - d$z)),
  "RMSE della media [{{u}}]" = f(rmse(media - d$z)),
  "Rapporto fra i due RMSE" = f(rmse(prev - d$z) / rmse(media - d$z))
)
data <- data.frame(sito = observations$sito, x = d$x, y = d$y, valore = d$z, previsione = signif(prev, 4),
                   media = signif(media, 4), gruppo = as.integer(factor(gruppo)))

# Carta della previsione IDW con tutti i siti; semivariogramma con il modello; valori osservati contro
# previsioni della validazione.
griglia <- expand.grid(x = seq(min(d$x), max(d$x), length.out = 60),
                       y = seq(min(d$y), max(d$y), length.out = 60))
griglia$z <- prevedi(d, griglia)
g1 <- ggplot(griglia, aes(x, y, fill = z)) + geom_raster() + coord_equal() +
  geom_point(data = d, aes(x, y), inherit.aes = FALSE, shape = 21, fill = NA, colour = "#122D3B", size = 1.6) +
  scale_fill_gradientn(colours = c("#153F56", "#298C9C", "#B8CDB2", "#F1D889", "#AD542F"), name = NULL) +
  labs(title = "{{titolo1}}", subtitle = paste("IDW con esponente", p$potenza, "· tendenza", p$tendenza),
       x = "Est [{{ul}}]", y = "Nord [{{ul}}]") +
  theme(legend.position = "right", legend.key.height = unit(1.4, "cm"))
curva <- data.frame(h = seq(0, limite, length.out = 200))
curva$gamma <- esponenziale(fit$par, curva$h)
g2 <- ggplot(vario, aes(h, gamma)) +
  geom_hline(yintercept = c(pepita, soglia), linetype = "dashed", colour = "grey55") +
  geom_line(data = curva, colour = col_geo[2], linewidth = 1) +
  geom_point(aes(size = coppie), colour = col_geo[1], alpha = 0.85) +
  scale_size_area(max_size = 5, guide = "none") +
  labs(title = "Semivariogramma empirico e modello",
       subtitle = "Tratteggio: pepita e soglia; punti proporzionali alle coppie",
       x = "Distanza [{{ul}}]", y = "Semivarianza [{{u2}}]")
g3 <- ggplot(data.frame(osservato = d$z, previsto = prev), aes(previsto, osservato)) +
  geom_abline(slope = 1, intercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2, alpha = 0.8) +
  labs(title = "Validazione di IDW",
       subtitle = if (p$validazione == "singola") "Esclusione di un sito alla volta" else "Esclusione di un blocco alla volta",
       x = "Previsto [{{u}}]", y = "Osservato [{{u}}]")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M11',
    prerequisites=['M07', 'M11'],
    preparation='Coordinate e distanze euclidee, regressione lineare, matrici di pesi, test di permutazione, validazione incrociata.',
    formula=r'\begin{gathered}I=\dfrac{n}{S_0}\,\dfrac{\sum_i\sum_j w_{ij}(z_i-\bar z)(z_j-\bar z)}{\sum_i (z_i-\bar z)^2}\\ \gamma(h)=c_0+c_1\left(1-e^{-3h/a}\right)\\ \hat z(s_0)=\dfrac{\sum_i d_{i0}^{-p}\,z_i}{\sum_i d_{i0}^{-p}}\end{gathered}',
    formulaExplanation='L’indice di Moran I confronta gli scarti dalla media dei siti collegati dai pesi w_ij, con S₀ somma dei pesi: valori positivi indicano vicini simili. Il semivariogramma esponenziale γ(h) parte dalla pepita c₀, che raccoglie l’errore di misura e la variabilità a distanze minori della spaziatura dei campioni, e raggiunge il 95% della soglia c₀ + c₁ alla distanza a, il range pratico. IDW prevede in s₀ una media dei valori pesata con l’inverso della distanza d_i0 elevato all’esponente p.',
    controls=[
        dict(key='k', type='number', label='Vicini per l’indice di Moran', value=6, min=3, max=12, step=1),
        dict(key='tendenza', type='select', label='Tendenza lineare nelle coordinate', value='conservata',
             options=[dict(value='conservata', label='Conservata nei valori'), dict(value='rimossa', label='Rimossa e aggiunta alle previsioni')]),
        dict(key='validazione', type='select', label='Validazione', value='singola',
             options=[dict(value='singola', label='Esclusione di un sito alla volta'),
                      dict(value='blocchi', label='Esclusione di un blocco di una griglia 4 × 4')]),
        dict(key='potenza', type='number', label='Esponente di IDW', value=2, min=1, max=3, step=0.5),
    ],
    code=CODE,
    limitations=[
        'IDW ignora il semivariogramma e manca di un intervallo di previsione; il kriging ordinario sceglie i pesi dal modello di dipendenza e stima la varianza di previsione.',
        'Il semivariogramma calcolato su tutte le coppie presuppone la stessa dipendenza in ogni direzione; una dipendenza anisotropa richiede semivariogrammi direzionali.',
    ],
    sources=[
        dict(label='Moran 1950 · Notes on continuous stochastic phenomena, Biometrika 37', url='https://doi.org/10.1093/biomet/37.1-2.17'),
        dict(label='Roberts e colleghi 2017 · Validazione incrociata per dati con struttura spaziale, Ecography 40', url='https://doi.org/10.1111/ecog.02881'),
        dict(label='R · documentazione di optim', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/optim.html'),
    ],
    reading='Con [[p.k]] vicini l’indice di Moran vale [[Indice di Moran]], con p = [[p del test di permutazione]] su 499 permutazioni. Con la tendenza [[p.tendenza]] il semivariogramma ha pepita [[Pepita [{{u2}}]]] {{u2}}, pari al [[Quota della pepita [%]]]% della soglia, e range pratico [[Range pratico [{{ul}}]]] {{ul}}. Nella validazione con [[Gruppi di validazione]] gruppi, IDW con esponente [[p.potenza]] ha RMSE [[RMSE di IDW [{{u}}]]] {{u}} contro [[RMSE della media [{{u}}]]] {{u}} della media dei siti rimasti, con rapporto [[Rapporto fra i due RMSE]].',
    variants=[],
    seed_help='Il seme determina le 499 permutazioni del test di Moran; gli altri risultati non dipendono dal seme.',
    guide=dict(
        introduction='I valori misurati in luoghi vicini tendono a somigliarsi, e questa dipendenza si misura, si modella e si usa per prevedere i luoghi non campionati. La soluzione calcola l’indice di Moran con un test di permutazione, stima il semivariogramma con un modello esponenziale e valuta le previsioni IDW escludendo siti o blocchi, con la media dei siti rimasti come riferimento.',
        hints=[
            'Una tendenza che attraversa tutta l’area rende simili i siti vicini: l’indice di Moran distingue questa somiglianza da una dipendenza locale?',
            'Se i campioni formano gruppi compatti, che cosa resta disponibile per la previsione quando si esclude un solo sito?',
            'Che parte della variabilità può prevedere un’interpolazione quando la pepita vale metà della soglia?',
        ],
        stages=[
            dict(title='Preparare coordinate e valori', blocks=[0],
                 explanation='Il codice copia coordinate e valori, verifica l’assenza di valori mancanti e di siti coincidenti e stima un piano lm(z ~ x + y). Con la tendenza rimossa l’analisi usa i residui del piano, altrimenti gli scarti dalla media; D contiene le distanze fra tutte le coppie di siti.',
                 observe='Con i parametri iniziali l’analisi usa [[v0|Siti]] siti.'),
            dict(title='Misurare l’associazione con l’indice di Moran', blocks=[1],
                 explanation='Ogni sito riceve peso 1 verso i suoi k vicini più prossimi; la matrice viene resa simmetrica. moran calcola l’indice dagli scarti dalla media, e replicate lo ricalcola su 499 permutazioni dei valori fra i siti, che conservano la geometria. Il valore p conta le permutazioni con indice almeno pari a quello osservato.',
                 observe='Con [[v0|Siti]] siti e 6 vicini l’indice vale [[v0|Indice di Moran]], con p = [[v0|p del test di permutazione]].'),
            dict(title='Stimare il semivariogramma', blocks=[2],
                 explanation='Per ogni coppia il codice calcola distanza e semidifferenza quadratica, poi media le coppie in 12 classi di distanza fino a metà della distanza massima. optim stima pepita, contributo e range pratico del modello esponenziale minimizzando gli scarti quadratici pesati con il numero di coppie, entro limiti che mantengono i parametri positivi.',
                 observe='La pepita vale il [[v0|Quota della pepita [%]]]% della soglia e il range pratico [[v0|Range pratico [{{ul}}]]] {{ul}}.'),
            dict(title='Validare le previsioni IDW', blocks=[3],
                 explanation='Il codice esclude a turno un sito oppure un blocco della griglia 4 × 4, stima con i siti rimasti la tendenza, quando richiesta, e prevede i siti esclusi con la funzione idw di R/lab-common.R; come riferimento usa la media dei siti rimasti. Gli errori di tutti i siti danno i due RMSE e il loro rapporto.',
                 observe='Il rapporto fra l’RMSE di IDW e quello della media vale [[v0|Rapporto fra i due RMSE]].'),
            dict(title='Rappresentare carta, semivariogramma e validazione', blocks=[4],
                 explanation='Il primo grafico riporta la previsione IDW su una griglia di 60 × 60 nodi con tutti i siti, indicati dai cerchi. Il secondo mostra le semivarianze delle classi, con area proporzionale al numero di coppie, il modello stimato e le linee di pepita e soglia. Il terzo confronta valori osservati e previsioni della validazione con la diagonale.',
                 observe='La carta riproduce i valori nei siti e diventa uniforme lontano da essi.'),
        ],
        interpretation=[],
        alternatives=[
            'Il kriging ordinario, per esempio con il pacchetto gstat, usa il modello del semivariogramma per scegliere i pesi e fornisce la varianza di previsione.',
            'L’indice di Geary e gli indicatori locali di associazione spaziale (LISA) descrivono la dipendenza in modo complementare all’indice di Moran.',
            'Una validazione a blocchi con lato scelto in base al range del semivariogramma rende i gruppi esclusi approssimativamente indipendenti da quelli usati per la stima.',
        ],
        pitfalls=[
            'Un indice di Moran elevato su dati con una tendenza regionale misura soprattutto la tendenza; la dipendenza locale si studia sui residui.',
            'Con campioni raggruppati l’esclusione di un sito alla volta lascia nella stima i vicini dello stesso gruppo e rende ottimistica la validazione.',
            'Oltre metà della distanza massima le classi del semivariogramma si basano su coppie di siti di margine e diventano instabili.',
        ],
    ),
)

WORLDS = {
    'M11-b': dict(
        planet='Siro b', family='forest', seed=11021,
        title='Biomassa delle foreste di Siro b e validazione spaziale',
        question='Una carta della biomassa forestale interpolata dalle parcelle di inventario è accurata quanto suggerisce la validazione per esclusione di una parcella alla volta?',
        narrative=[
            'Le foreste pluviali di Siro b coprono un altopiano di 50 km di lato. Le squadre di inventario misurano la biomassa epigea in parcelle raggruppate: in ciascuno di 25 siti di campionamento rilevano 5 parcelle a poche centinaia di metri l’una dall’altra, una disposizione dettata dagli accessi lungo le piste.',
            'Nel generatore il logaritmo della biomassa è un campo gaussiano con covarianza esponenziale e range pratico di 6 km, più una piccola componente indipendente da parcella a parcella. Le parcelle di uno stesso gruppo hanno quindi valori simili, mentre i gruppi distanti fra loro sono quasi indipendenti.',
            'P. Ploton e colleghi, con più di 190 000 parcelle di inventario dell’Africa centrale, mostrarono che una validazione che ignora l’autocorrelazione spaziale attribuisce a un modello di carta della biomassa la capacità di prevedere più di metà della variabilità, mentre una validazione spaziale ne rivela una capacità previsionale quasi nulla.',
        ],
        steps=[
            'Calcola l’indice di Moran con 6 e con 12 vicini e collega la differenza alla disposizione a gruppi.',
            'Confronta il rapporto fra gli RMSE con l’esclusione di una parcella e con l’esclusione di un blocco.',
            'Confronta il range pratico del semivariogramma con il lato dei blocchi, 12,5 km.',
        ],
        limitations=['Campione sintetico: la biomassa dipende soltanto dalla posizione, mentre nelle foreste reali varia anche con suolo, quota e storia dei disturbi.'],
        sources=[dict(label='Ploton e colleghi 2020 · Spatial validation reveals poor predictive performance of large-scale ecological mapping models', url='https://doi.org/10.1038/s41467-020-18321-y')],
        names=dict(oggetti='Parcelle di inventario forestale', est='est_km', nord='nord_km', var='biomassa_Mgha', ul='km', u='Mg/ha',
                   u2='(Mg/ha)²', titolo1='Biomassa epigea prevista con IDW'),
        variants=[dict(validazione='blocchi'), dict(k=12)],
        observe={'4': 'La carta forma macchie attorno ai gruppi di parcelle e diventa uniforme negli spazi vuoti fra di essi; il semivariogramma sale nei primi chilometri, e nella validazione per esclusione di una parcella i punti seguono la diagonale con una dispersione ampia.'},
        interpretation=[
            'Escludendo una parcella alla volta, IDW ha RMSE [[v0|RMSE di IDW [Mg/ha]]] Mg/ha contro [[v0|RMSE della media [Mg/ha]]] Mg/ha della media, con rapporto [[v0|Rapporto fra i due RMSE]]: le parcelle dello stesso gruppo, rimaste nella stima, forniscono vicini a poche centinaia di metri. Escludendo un blocco di 12,5 km di lato alla volta il rapporto sale a [[v1|Rapporto fra i due RMSE]]: lontano dai campioni la carta interpolata non migliora la media, come nel caso descritto da Ploton e colleghi.',
            'Il range pratico stimato, [[v0|Range pratico [km]]] km, è inferiore al lato dei blocchi, per cui le parcelle di un blocco escluso hanno pochi vicini correlati fra quelle rimaste. Con 6 vicini l’indice di Moran vale [[v0|Indice di Moran]]; con 12 scende a [[v2|Indice di Moran]], perché i pesi raggiungono parcelle di altri gruppi, distanti e poco correlate.',
        ],
        gen=dict(prefisso='P', disposizione='cluster', n_cluster=25, per_cluster=5, sd_cluster=0.4, lato=50, cifre_xy=2,
                 media=5.5, tx=0, ty=0, soglia_c=0.12, range=6, pepita=0.005, scala='log', cifre=3),
        columns=dict(sito='identificativo della parcella', est_km='coordinata est, km', nord_km='coordinata nord, km',
                     biomassa_Mgha='biomassa epigea, Mg/ha'),
        dataset='Campione sintetico di 125 parcelle di inventario in 25 gruppi',
        processing=['25 centri uniformi in un quadrato di 50 km; 5 parcelle per centro a distanza normale con deviazione standard 0,4 km.',
                    'Logaritmo naturale della biomassa = 5,5 + campo gaussiano con varianza 0,12 e covarianza esponenziale di range pratico 6 km + componente indipendente con varianza 0,005.'],
        limits=['Nessuna covariata ambientale e nessun errore di misura distinto dalla componente indipendente.'],
    ),
    'M11-e': dict(
        planet='Siro e', family='desert', seed=11051,
        title='Granulometria delle sabbie nel mare di dune di Siro e',
        question='Il diametro dei granuli diminuisce sottovento nel mare di dune di Siro e, e quale struttura spaziale resta una volta rimossa la tendenza?',
        narrative=[
            'Il mare di dune di Siro e si estende per 60 km nella direzione dei venti dominanti, da ovest verso est. Nei deserti terrestri la granulometria varia lungo il trasporto in modi diversi: G. Bertolini e colleghi ricordano che alcuni mari di sabbia attuali, come il Namib, mostrano un affinamento sottovento, mentre in altri, come il Ténéré e i deserti australiani, manca una tendenza chiara.',
            'Il campione sintetico contiene 110 campioni di sabbia superficiale con il diametro mediano dei granuli. Nel generatore il diametro diminuisce di 0,003 mm per km verso est, circa da 0,36 a 0,18 mm, e varia attorno alla tendenza secondo un campo esponenziale con range pratico di 8 km, come le differenze fra popolazioni di sabbia di sorgente locale descritte da R. P. Langford e colleghi nel campo di dune di White Sands.',
            'Una tendenza regionale rende simili tutti i siti vicini e fa crescere la semivarianza con la distanza senza un limite: indice di Moran e semivariogramma calcolati sui valori misurano allora soprattutto la tendenza. L’indagine confronta l’analisi dei valori con quella dei residui del piano.',
        ],
        steps=[
            'Calcola indice di Moran e semivariogramma con la tendenza conservata e con la tendenza rimossa.',
            'Confronta il range pratico stimato nei due casi con gli 8 km del generatore.',
            'Nella validazione a blocchi confronta l’errore di IDW con la tendenza conservata e rimossa.',
        ],
        limitations=['Campione sintetico: la tendenza è lineare e la dipendenza isotropa, mentre nei mari di sabbia reali creste e corridoi interdunari producono una struttura allungata nella direzione delle dune.'],
        sources=[
            dict(label='Bertolini e colleghi 2023 · Controls on grain-size distribution in an ancient sand sea, Sedimentology 70', url='https://abdn.elsevierpure.com/en/publications/controls-on-grain-size-distribution-in-an-ancient-sand-sea'),
            dict(label='Langford, Gill e Jones 2016 · Granulometria e sorgenti locali a White Sands', url='https://scholarworks.utep.edu/geo_papers/53'),
        ],
        names=dict(oggetti='Campioni di sabbia eolica', est='est_km', nord='nord_km', var='d50_mm', ul='km', u='mm', u2='mm²',
                   titolo1='Diametro mediano dei granuli previsto con IDW'),
        variants=[dict(tendenza='rimossa'), dict(validazione='blocchi'), dict(validazione='blocchi', tendenza='rimossa')],
        observe={'4': 'La carta passa dai toni caldi a ovest a quelli freddi a est; il semivariogramma dei valori cresce lungo tutto l’intervallo di distanze senza appiattirsi, e nella validazione i punti seguono la diagonale.'},
        interpretation=[
            'Con la tendenza conservata l’indice di Moran vale [[v0|Indice di Moran]] e il semivariogramma cresce senza raggiungere una soglia: il range stimato, [[v0|Range pratico [km]]] km, si ferma al limite superiore consentito al modello. Rimossa la tendenza, l’indice scende a [[v1|Indice di Moran]], con p = [[v1|p del test di permutazione]], e il semivariogramma dei residui raggiunge la soglia a [[v1|Range pratico [km]]] km, vicino agli 8 km del generatore, con una pepita pari al [[v1|Quota della pepita [%]]]% della soglia.',
            'Nella validazione a blocchi IDW sui valori ha rapporto [[v2|Rapporto fra i due RMSE]] con la media; con la tendenza rimossa e aggiunta alle previsioni il rapporto scende a [[v3|Rapporto fra i due RMSE]]. Un blocco escluso al margine orientale lascia a IDW soltanto siti situati più a ovest, con granuli più grossi, e la media pesata non può scendere sotto il minimo dei valori rimasti; il piano stimato porta l’informazione regionale dentro il blocco.',
        ],
        gen=dict(prefisso='D', disposizione='uniforme', n=110, lato=60, cifre_xy=2,
                 media=0.36, tx=-0.003, ty=0, soglia_c=0.0004, range=8, pepita=0.0001, scala='lineare', cifre=3),
        columns=dict(sito='identificativo del campione', est_km='coordinata est, km', nord_km='coordinata nord, km',
                     d50_mm='diametro mediano dei granuli, mm'),
        dataset='Campione sintetico di 110 sabbie superficiali di un mare di dune',
        processing=['Siti uniformi in un quadrato di 60 km.',
                    'Diametro mediano = 0,36 mm − 0,003 mm/km per la coordinata est + campo gaussiano con varianza 0,0004 mm² e range pratico 8 km + componente indipendente con varianza 0,0001 mm².'],
        limits=['Dipendenza isotropa, nessuna differenza fra cresta e corridoio interdunare.'],
    ),
    'M11-f': dict(
        planet='Siro f', family='arctic', seed=11061,
        title='Spessore della neve su un lastrone di ghiaccio marino di Siro f',
        question='Quanta parte della variabilità dello spessore della neve su un lastrone di Siro f si può prevedere dai punti vicini, e quale esponente di IDW dà l’errore minore?',
        narrative=[
            'Sul ghiaccio marino di Siro f il vento ridistribuisce la neve in dune, creste e solchi. Sulla Terra lo spessore della neve sul ghiaccio marino si misura con sonde lungo transetti e griglie: R. Mallett e colleghi, con le misure delle stazioni sovietiche alla deriva, ne hanno descritto la distribuzione alla scala inferiore al chilometro.',
            'Il campione sintetico contiene 200 misure in un riquadro di 300 m di lato. Nel generatore il logaritmo dello spessore somma un campo esponenziale con range pratico di 80 m, una componente indipendente da punto a punto, che rappresenta le forme del vento più piccole della spaziatura dei campioni, e un lieve aumento verso nord, dove il lastrone confina con una cresta di pressione. Lo spessore medio vale circa 34 cm, con coefficiente di variazione 0,42.',
            'L. Huang e colleghi hanno trovato che le lunghezze di correlazione dello spessore della neve, stimate dai semivariogrammi, crescono con lo spessore del ghiaccio e aumentano dopo gli episodi di trasporto eolico. Una pepita elevata pone un limite a ogni interpolazione: la parte della variabilità che non è correlata alla scala della spaziatura resta imprevedibile.',
        ],
        steps=[
            'Leggi pepita e soglia del semivariogramma e calcola la quota di variabilità non correlata.',
            'Confronta il rapporto fra gli RMSE con esponente 1, 2 e 3.',
            'Confronta l’esclusione di un punto con quella di un blocco di 75 m di lato.',
        ],
        limitations=['Campione sintetico: la dipendenza è isotropa, mentre le dune di neve reali sono allungate nella direzione del vento e producono semivariogrammi diversi lungo e attraverso il vento.'],
        sources=[
            dict(label='Mallett e colleghi 2022 · Distribuzione della neve sul ghiaccio marino artico dalle stazioni sovietiche alla deriva', url='https://par.nsf.gov/servlets/purl/10366288'),
            dict(label='Huang e colleghi 2026 · Snow depth distributions on sea ice of different ages and thicknesses', url='https://doi.org/10.5194/tc-20-2825-2026'),
        ],
        names=dict(oggetti='Misure di spessore della neve', est='est_m', nord='nord_m', var='neve_cm', ul='m', u='cm', u2='cm²',
                   titolo1='Spessore della neve previsto con IDW'),
        variants=[dict(potenza=1), dict(potenza=3), dict(validazione='blocchi')],
        observe={'4': 'La carta mostra macchie piccole attorno ai singoli punti; il semivariogramma parte da una pepita pari a circa metà della soglia e vi si avvicina oltre i 100 m, e nella validazione i punti formano una nuvola ampia attorno alla diagonale.'},
        interpretation=[
            'La pepita vale il [[v0|Quota della pepita [%]]]% della soglia: più di metà della varianza dello spessore non è correlata alla scala della spaziatura dei campioni. Escludendo un punto alla volta, IDW con esponente 2 ha RMSE [[v0|RMSE di IDW [cm]]] cm contro [[v0|RMSE della media [cm]]] cm della media, con rapporto [[v0|Rapporto fra i due RMSE]]; con esponente 1 il rapporto vale [[v1|Rapporto fra i due RMSE]], con esponente 3 [[v2|Rapporto fra i due RMSE]]. Un esponente basso avvicina la previsione alla media generale, uno alto al punto più vicino, che con una pepita elevata porta con sé molto errore.',
            'Escludendo blocchi di 75 m di lato il rapporto sale a [[v3|Rapporto fra i due RMSE]]: i punti rimasti più vicini distano decine di metri, e la correlazione che resta a quelle distanze migliora la media soltanto di poco. Il range pratico stimato, [[v0|Range pratico [m]]] m, descrive la distanza alla quale la correlazione si esaurisce, mentre la pepita fissa il limite inferiore dell’errore di qualunque interpolazione.',
        ],
        gen=dict(prefisso='N', disposizione='uniforme', n=200, lato=300, cifre_xy=1,
                 media=3.3, tx=0, ty=0.0006, soglia_c=0.1, range=80, pepita=0.065, scala='log', cifre=3),
        columns=dict(sito='identificativo della misura', est_m='coordinata est, m', nord_m='coordinata nord, m',
                     neve_cm='spessore della neve, cm'),
        dataset='Campione sintetico di 200 spessori della neve su un lastrone di ghiaccio marino',
        processing=['Punti uniformi in un quadrato di 300 m.',
                    'Logaritmo naturale dello spessore = 3,3 + 0,0006 per la coordinata nord in m + campo gaussiano con varianza 0,1 e range pratico 80 m + componente indipendente con varianza 0,065.'],
        limits=['Dipendenza isotropa, nessun errore di misura distinto dalla variabilità a piccola scala.'],
    ),
}
