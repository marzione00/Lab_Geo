# M17 · Composizioni: sostituzione dei valori sotto il limite, chiusure diverse, centri e bilanci.
CODE = r"""# {{campione}}: ogni riga è una composizione in {{unita}}; un valore negativo indica una misura sotto il limite
# di rivelabilità, pari al suo valore assoluto. La sottocomposizione esclude {{esclusa}}.
d <- observations
tutte <- c({{parti}})
parti <- if (p$composizione == "sottocomposizione") setdiff(tutte, "{{esclusa}}") else tutte
stopifnot(all(c("gruppo", tutte) %in% names(d)), !anyNA(d[tutte]), all(d[tutte] != 0),
          all(d$gruppo %in% c("{{G1}}", "{{G2}}")))
chiudi <- function(cols) {
  M <- as.matrix(d[cols])
  M[M < 0] <- p$fattore * abs(M[M < 0])
  M / rowSums(M)
}
X <- chiudi(parti)
sotto <- rowSums(d[parti] < 0)

# Associazioni entro il gruppo {{G1}}: correlazioni fra percentuali nella composizione completa e nella
# sottocomposizione, varianze dei log-rapporti, che dipendono soltanto dalle due parti confrontate.
uno <- d$gruppo == "{{G1}}"
Xc <- chiudi(tutte)[uno, ]
Xs <- chiudi(setdiff(tutte, "{{esclusa}}"))[uno, ]
coppie <- combn(setdiff(tutte, "{{esclusa}}"), 2)
r_c <- apply(coppie, 2, function(k) cor(Xc[, k[1]], Xc[, k[2]]))
r_s <- apply(coppie, 2, function(k) cor(Xs[, k[1]], Xs[, k[2]]))
r_x <- apply(combn(parti, 2), 2, function(k) cor(X[uno, k[1]], X[uno, k[2]]))
vlr <- function(Y) var(log(Y[, "{{a}}"] / Y[, "{{b}}"]))

# Centri dei gruppi, aritmetico oppure geometrico richiuso, e bilancio {{bil}}: logaritmo del rapporto fra
# le medie geometriche dei due gruppi di parti, con il fattore che lo rende una coordinata ortonormale.
centro <- function(Y) {
  if (p$centro == "aritmetico") return(colMeans(Y))
  g <- exp(colMeans(log(Y)))
  g / sum(g)
}
C1 <- centro(X[d$gruppo == "{{G1}}", , drop = FALSE])
C2 <- centro(X[d$gruppo == "{{G2}}", , drop = FALSE])
num <- intersect(c({{num}}), parti)
den <- intersect(c({{den}}), parti)
L <- log(X)
bil <- sqrt(length(num) * length(den) / (length(num) + length(den))) *
  (rowMeans(L[, num, drop = FALSE]) - rowMeans(L[, den, drop = FALSE]))
tt <- t.test(bil[d$gruppo == "{{G2}}"], bil[d$gruppo == "{{G1}}"])
metrics <- metric(
  "Campioni" = nrow(d),
  "Parti analizzate" = length(parti),
  "Valori sotto il limite" = sum(sotto),
  "Correlazioni negative fra le coppie [%]" = f(100 * mean(r_x < 0)),
  "Correlazione fra {{a}} e {{b}}" = f(cor(X[uno, "{{a}}"], X[uno, "{{b}}"]), 2),
  "Correlazione fra {{a}} e {{b}} nella composizione completa" = f(cor(Xc[, "{{a}}"], Xc[, "{{b}}"]), 2),
  "Correlazione fra {{a}} e {{b}} nella sottocomposizione" = f(cor(Xs[, "{{a}}"], Xs[, "{{b}}"]), 2),
  "Varianza di ln({{a}}/{{b}}) nella composizione completa" = f(vlr(Xc)),
  "Varianza di ln({{a}}/{{b}}) nella sottocomposizione" = f(vlr(Xs)),
  "{{a}} nel centro di {{G1}} [%]" = f(100 * C1[["{{a}}"]]),
  "{{a}} nel centro di {{G2}} [%]" = f(100 * C2[["{{a}}"]]),
  "Bilancio medio in {{G1}}" = f(mean(bil[d$gruppo == "{{G1}}"])),
  "Bilancio medio in {{G2}}" = f(mean(bil[d$gruppo == "{{G2}}"])),
  "Differenza di bilancio {{G2}} meno {{G1}}" = f(tt$estimate[[1]] - tt$estimate[[2]]),
  "Limite inferiore al 95%" = f(tt$conf.int[1]),
  "Limite superiore al 95%" = f(tt$conf.int[2])
)
data <- data.frame(campione = d$campione, gruppo = factor(d$gruppo, c("{{G1}}", "{{G2}}")),
                   bilancio = round(bil, 4), sotto_limite = sotto)

# Diagramma ternario di {{t1}}, {{t2}} e {{t3}} con i centri dei gruppi; correlazioni fra le stesse coppie
# nella composizione completa e nella sottocomposizione; bilancio per gruppo.
ternario <- function(Y) {
  Y <- as.data.frame(Y)
  T <- cbind(with(Y, {{e1}}), with(Y, {{e2}}), with(Y, {{e3}}))
  T <- T / rowSums(T)
  data.frame(x = T[, 2] + T[, 3] / 2, y = T[, 3] * sqrt(3) / 2)
}
pt <- cbind(ternario(X), gruppo = factor(d$gruppo, c("{{G1}}", "{{G2}}")))
ct <- cbind(ternario(rbind(C1, C2)), gruppo = factor(c("{{G1}}", "{{G2}}"), c("{{G1}}", "{{G2}}")))
bordo <- data.frame(x = c(0, 1, 0.5, 0), y = c(0, 0, sqrt(3) / 2, 0))
vertici <- data.frame(x = c(-0.04, 1.04, 0.5), y = c(-0.05, -0.05, sqrt(3) / 2 + 0.05),
                      lab = c("{{t1}}", "{{t2}}", "{{t3}}"))
g1 <- ggplot(pt, aes(x, y, colour = gruppo)) +
  geom_path(data = bordo, aes(x, y), colour = "grey50", inherit.aes = FALSE) +
  geom_point(alpha = 0.6, size = 1.8) +
  geom_point(data = ct, shape = 23, size = 5, fill = "white", stroke = 1.5) +
  geom_text(data = vertici, aes(x, y, label = lab), inherit.aes = FALSE, size = 5) +
  scale_colour_manual(values = col_geo[1:2]) + coord_equal(xlim = c(-0.2, 1.2), clip = "off") +
  theme(axis.text = element_blank(), axis.title = element_blank(), panel.grid.major = element_blank()) +
  labs(title = "Diagramma ternario",
       subtitle = paste("Rombi: centri", if (p$centro == "aritmetico") "aritmetici" else "geometrici",
                        "dei gruppi"))
cop <- data.frame(coppia = rep(apply(coppie, 2, paste, collapse = "–"), 2), r = c(r_c, r_s),
                  composizione = rep(c("Completa", "Senza {{esclusa}}"), each = ncol(coppie)))
g2 <- ggplot(cop, aes(r, reorder(coppia, r), colour = composizione)) +
  geom_vline(xintercept = 0, colour = "grey60") +
  geom_line(aes(group = coppia), colour = "grey70") + geom_point(size = 2.6) +
  scale_colour_manual(values = col_geo[1:2]) +
  labs(title = "Correlazioni fra percentuali",
       subtitle = "Gruppo {{G1}} · stesse coppie, due chiusure diverse", x = "Correlazione", y = NULL)
g3 <- ggplot(data, aes(gruppo, bilancio, colour = gruppo)) + geom_boxplot(outlier.shape = NA, width = 0.5) +
  geom_jitter(aes(shape = sotto_limite > 0), width = 0.15, size = 2, alpha = 0.7) +
  scale_colour_manual(values = col_geo[1:2], guide = "none") +
  scale_shape_manual(values = c("FALSE" = 16, "TRUE" = 4),
                     labels = c("Tutte misurate", "Con valori sostituiti")) +
  labs(title = "Bilancio {{bil}}",
       subtitle = paste("Valori sotto il limite sostituiti con", format(p$fattore, decimal.mark = ","),
                        "volte il limite"), x = NULL, y = "Bilancio")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M17',
    prerequisites=['M04', 'M17'],
    preparation='Logaritmi e rapporti, media geometrica, correlazione, test t di Welch.',
    formula=r'\begin{gathered}\mathcal C(\mathbf x)=\dfrac{\mathbf x}{\sum_j x_j},\qquad \bar{\mathbf x}_{\mathrm{geo}}=\mathcal C\!\left(e^{\overline{\ln x_1}},\dots,e^{\overline{\ln x_D}}\right)\\ b=\sqrt{\dfrac{rs}{r+s}}\,\ln\dfrac{\left(\prod_{i\in R}x_i\right)^{1/r}}{\left(\prod_{j\in S}x_j\right)^{1/s}},\qquad \operatorname{var}\left(\ln\dfrac{x_i}{x_j}\right)\end{gathered}',
    formulaExplanation='La chiusura C divide ogni composizione per la somma delle sue parti. Il centro geometrico richiude le medie geometriche delle singole parti; il centro aritmetico media direttamente le proporzioni. Il bilancio b confronta le medie geometriche di un gruppo R di r parti e di un gruppo S di s parti, e il fattore sotto radice lo rende una coordinata ortonormale. La varianza del logaritmo del rapporto fra due parti resta la stessa in ogni sottocomposizione che le contiene entrambe.',
    controls=[
        dict(key='composizione', type='select', label='Parti analizzate', value='completa',
             options=[dict(value='completa', label='Composizione completa'), dict(value='sottocomposizione', label='Sottocomposizione senza {{esclusa}}')]),
        dict(key='centro', type='select', label='Centro dei gruppi', value='aritmetico',
             options=[dict(value='aritmetico', label='Media aritmetica delle proporzioni'), dict(value='geometrico', label='Medie geometriche richiuse')]),
        dict(key='fattore', type='number', label='Frazione del limite assegnata ai valori sotto il limite', value=0.65, min=0.1, max=1, step=0.05),
    ],
    code=CODE,
    limitations=[
        'La sostituzione con una frazione fissa del limite tratta allo stesso modo tutti i valori sotto il limite; i metodi basati su modelli dei log-rapporti stimano un valore diverso per ogni campione.',
        'Il confronto dei bilanci usa il test t di Welch, che presuppone bilanci approssimativamente normali in ciascun gruppo.',
        'Le correlazioni fra proporzioni sono calcolate entro un solo gruppo, perché mescolando gruppi diversi la distanza fra i loro centri domina le correlazioni.',
    ],
    sources=[
        dict(label='Aitchison 1982 · The statistical analysis of compositional data, Journal of the Royal Statistical Society B 44', url='https://doi.org/10.1111/j.2517-6161.1982.tb01195.x'),
        dict(label='Egozcue e Pawlowsky-Glahn 2005 · Groups of parts and their balances in compositional data analysis, Mathematical Geology 37', url='https://doi.org/10.1007/s11004-005-7381-9'),
    ],
    reading='Con [[Parti analizzate]] parti su [[Campioni]] campioni, [[Valori sotto il limite]] valori sotto il limite di rivelabilità ricevono [[p.fattore]] volte il limite. Quota di coppie con correlazione negativa nel gruppo {{G1}}: [[Correlazioni negative fra le coppie [%]]]%; la correlazione fra {{a}} e {{b}} vale [[Correlazione fra {{a}} e {{b}} nella composizione completa]] nella composizione completa e [[Correlazione fra {{a}} e {{b}} nella sottocomposizione]] senza {{esclusa}}, mentre la varianza di ln({{a}}/{{b}}) vale [[Varianza di ln({{a}}/{{b}}) nella composizione completa]] e [[Varianza di ln({{a}}/{{b}}) nella sottocomposizione]]. Nel centro [[p.centro]] {{a}} vale [[{{a}} nel centro di {{G1}} [%]]]% in {{G1}} e [[{{a}} nel centro di {{G2}} [%]]]% in {{G2}}. Il bilancio {{bil}} vale in media [[Bilancio medio in {{G1}}]] in {{G1}} e [[Bilancio medio in {{G2}}]] in {{G2}}; la differenza, [[Differenza di bilancio {{G2}} meno {{G1}}]], ha intervallo al 95% da [[Limite inferiore al 95%]] a [[Limite superiore al 95%]].',
    variants=[],
    guide=dict(
        introduction='Una composizione porta informazione relativa: contano i rapporti fra le parti, e la somma costante lega le proporzioni fra loro. La soluzione sostituisce i valori sotto il limite di rivelabilità, confronta le correlazioni fra proporzioni in due chiusure diverse con le varianze dei log-rapporti, calcola i centri dei gruppi e li confronta con un bilancio fra due insiemi di parti.',
        hints=[
            'Se una parte domina la somma, che cosa accade alle proporzioni delle altre quando essa aumenta?',
            'Il rapporto fra due parti cambia se si elimina una terza parte e si richiude la composizione?',
            'Il logaritmo di zero è definito?',
        ],
        stages=[
            dict(title='Sostituire e chiudere', blocks=[0],
                 explanation='Il codice verifica colonne e gruppi, individua i valori negativi, che indicano misure sotto il limite, e li sostituisce con una frazione del limite. La chiusura divide poi ogni riga per la sua somma: i rapporti fra le parti misurate restano quelli originali, come nella sostituzione moltiplicativa.',
                 observe='Con i parametri iniziali i valori sotto il limite sono [[v0|Valori sotto il limite]].'),
            dict(title='Confrontare le associazioni', blocks=[1],
                 explanation='Entro il gruppo {{G1}} il codice calcola le correlazioni fra proporzioni per tutte le coppie, prima nella composizione completa e poi senza {{esclusa}}, e la varianza del logaritmo del rapporto fra {{a}} e {{b}} nelle due chiusure.',
                 observe='La correlazione fra {{a}} e {{b}} vale [[v0|Correlazione fra {{a}} e {{b}} nella composizione completa]] nella composizione completa e [[v0|Correlazione fra {{a}} e {{b}} nella sottocomposizione]] senza {{esclusa}}.'),
            dict(title='Calcolare centri e bilancio', blocks=[2],
                 explanation='centro restituisce la media aritmetica delle proporzioni oppure il centro geometrico richiuso. Il bilancio {{bil}} confronta le medie geometriche dei due insiemi di parti, limitati alle parti presenti nella composizione analizzata, e il test t di Welch stima la differenza fra i gruppi con il suo intervallo al 95%.',
                 observe='Con i parametri iniziali la differenza di bilancio vale [[v0|Differenza di bilancio {{G2}} meno {{G1}}]].'),
            dict(title='Rappresentare composizioni, correlazioni e bilanci', blocks=[3],
                 explanation='Il diagramma ternario richiude tre parti, o loro somme, e le colloca in un triangolo equilatero, con i rombi nei centri dei gruppi. Il secondo grafico confronta le correlazioni delle stesse coppie nelle due chiusure. Il terzo mostra i bilanci per gruppo e distingue i campioni con valori sostituiti.',
                 observe='Le correlazioni di alcune coppie cambiano molto fra le due chiusure, fino a cambiare segno.'),
        ],
        interpretation=[],
        alternatives=[
            'Il pacchetto compositions implementa chiusura, trasformazioni clr e ilr, bilanci e diagrammi ternari.',
            'Il pacchetto zCompositions sostituisce i valori sotto il limite con metodi moltiplicativi e con algoritmi basati sui log-rapporti.',
            'L’analisi in componenti principali dei dati trasformati con il log-rapporto centrato, rappresentata con un biplot, descrive insieme la variabilità di tutte le parti.',
        ],
        pitfalls=[
            'Interpretare le correlazioni fra proporzioni come associazioni fra quantità assolute: la chiusura le altera, e il loro valore dipende dalle parti incluse.',
            'Riassumere un gruppo con la media aritmetica delle proporzioni senza confrontarla con il centro geometrico, che deriva dai log-rapporti.',
            'Sostituire i valori sotto il limite con zero o con il limite stesso senza valutare l’effetto della scelta sui log-rapporti.',
        ],
    ),
)

COLS = dict(campione='identificativo del campione')

WORLDS = {
    'M17-b': dict(
        planet='Proteo b', family='arctic', seed=17021,
        title='Till e depositi glaciolacustri di Proteo b',
        question='In che cosa differisce la granulometria del till da quella dei depositi glaciolacustri di Proteo b, e quanto dipende il confronto dalla ghiaia sotto il limite di rivelabilità?',
        narrative=[
            'Sul margine di una calotta di Proteo b si alternano depositi di till e sedimenti deposti in laghi davanti al ghiacciaio. In 85 campioni setacciatura e sedimentazione forniscono le percentuali in peso di ghiaia, sabbia, limo e argilla; nei sedimenti glaciolacustri la ghiaia scende spesso sotto lo 0,5%, la soglia sotto cui il laboratorio non la quantifica.',
            'Il British Geological Survey descrive il till come una miscela eterogenea di argilla, sabbia, ghiaia e massi di dimensioni e forme molto variabili. Nel generatore il till contiene in media il 20% di ghiaia, con una variabilità che diluisce le altre parti, mentre i sedimenti glaciolacustri sono formati soprattutto da limo e argilla.',
            'Le classi di tessitura si definiscono sulla terra fine, che esclude la ghiaia. L’indagine confronta le correlazioni fra percentuali con e senza ghiaia, misura l’effetto della sostituzione dei valori sotto il limite sul bilancio fra parti fini e grossolane e confronta i centri dei due tipi di deposito.',
        ],
        steps=[
            'Confronta la correlazione fra sabbia e limo nel till con e senza ghiaia, e la varianza di ln(sabbia/limo).',
            'Varia la frazione del limite assegnata alla ghiaia e osserva il bilancio dei depositi glaciolacustri.',
            'Confronta il centro aritmetico e il centro geometrico della sabbia nei due depositi.',
        ],
        limitations=['Campione sintetico: i campioni sono indipendenti, e la granulometria reale descrive anche la distribuzione delle dimensioni dentro ogni classe.'],
        sources=[dict(label='British Geological Survey · Lexicon of Named Rock Units, Till', url='https://webapps.bgs.ac.uk/lexicon/lexicon.cfm?pub=TILL')],
        names=dict(campione='Analisi granulometriche', unita='percentuale in peso', parti='"ghiaia", "sabbia", "limo", "argilla"', esclusa='ghiaia',
                   G1='till', G2='glaciolacustre', a='sabbia', b='limo', bil='fini contro grossolani', num='"limo", "argilla"', den='"ghiaia", "sabbia"',
                   e1='sabbia', e2='limo', e3='argilla', t1='Sabbia', t2='Limo', t3='Argilla'),
        variants=[dict(composizione='sottocomposizione'), dict(fattore=0.1), dict(fattore=1), dict(centro='geometrico')],
        observe={'3': 'Nel diagramma ternario il till si raccoglie vicino al lato fra sabbia e limo e i sedimenti glaciolacustri verso limo e argilla; senza ghiaia le correlazioni fra sabbia e limo e fra sabbia e argilla diventano fortemente negative. I bilanci dei due depositi non si sovrappongono, e i campioni glaciolacustri con ghiaia sostituita occupano la parte alta della loro distribuzione.'},
        interpretation=[
            'Nel till la correlazione fra sabbia e limo vale [[v0|Correlazione fra sabbia e limo nella composizione completa]] nella composizione completa e [[v0|Correlazione fra sabbia e limo nella sottocomposizione]] senza ghiaia. Con la ghiaia presente, la sua variabilità diluisce insieme sabbia e limo e annulla la correlazione; richiudendo senza ghiaia, sabbia e limo formano gran parte della frazione fine e la correlazione diventa fortemente negativa. La varianza di ln(sabbia/limo), [[v0|Varianza di ln(sabbia/limo) nella composizione completa]], è identica nelle due chiusure, perché il rapporto fra le due parti non dipende dalle altre.',
            'Nei sedimenti glaciolacustri [[v0|Valori sotto il limite]] analisi su 40 riportano la ghiaia sotto lo 0,5%. Il bilancio fra fini e grossolani vale in media [[v2|Bilancio medio in glaciolacustre]] sostituendo questi valori con un decimo del limite, [[v0|Bilancio medio in glaciolacustre]] con 0,65 volte il limite e [[v3|Bilancio medio in glaciolacustre]] con il limite intero, e la differenza dal till passa da [[v2|Differenza di bilancio glaciolacustre meno till]] a [[v3|Differenza di bilancio glaciolacustre meno till]]: gli intervalli al 95% delle due scelte estreme non si sovrappongono, per cui la sostituzione sposta la stima oltre la sua incertezza statistica. Senza ghiaia il bilancio confronta limo e argilla con la sola sabbia, e la differenza scende a [[v1|Differenza di bilancio glaciolacustre meno till]].',
            'Nel till la sabbia vale [[v0|sabbia nel centro di till [%]]]% nel centro aritmetico e [[v4|sabbia nel centro di till [%]]]% nel centro geometrico; nei sedimenti glaciolacustri [[v0|sabbia nel centro di glaciolacustre [%]]]% e [[v4|sabbia nel centro di glaciolacustre [%]]]%. Il centro geometrico deriva dai log-rapporti e risente meno dei campioni con valori estremi delle parti più variabili, come la ghiaia del till.',
        ],
        gen=dict(gruppi=['till', 'glaciolacustre'], prefissi=['T', 'G'], n=[45, 40], parti=['ghiaia', 'sabbia', 'limo', 'argilla'],
                 medie=[[2.996, 3.689, 3.332, 2.485], [-0.916, 2.079, 4.007, 3.611]], sdlog=[0.6, 0.3, 0.25, 0.3], carichi=[0.5, 0, 0, 0],
                 totale=100, tot_sd=0, cifre=1, limiti=[0.5, 0, 0, 0]),
        columns=dict(COLS, gruppo='till oppure glaciolacustre', ghiaia='ghiaia, percentuale in peso; −0,5 indica un valore sotto 0,5',
                     sabbia='sabbia, percentuale in peso', limo='limo, percentuale in peso', argilla='argilla, percentuale in peso'),
        dataset='Campione sintetico di 85 analisi granulometriche di till e sedimenti glaciolacustri',
        processing=['Log-composizioni normali con medie ln(20, 40, 28, 12) nel till e ln(0,4; 8; 55; 37) nei sedimenti glaciolacustri, per ghiaia, sabbia, limo e argilla.',
                    'Deviazioni standard logaritmiche 0,6, 0,3, 0,25 e 0,3; un fattore comune con carico 0,5 sulla sola ghiaia.',
                    'Chiusura a 100, arrotondamento a 0,1 e ghiaia sotto 0,5% scritta come −0,5.'],
        limits=['Nessun errore di setacciatura, nessuna dipendenza fra campioni vicini.'],
    ),
    'M17-c': dict(
        planet='Proteo c', family='rocky', seed=17031,
        title='Le correlazioni degli ossidi maggiori nelle lave di Proteo c',
        question='Le correlazioni fra gli ossidi maggiori delle lave di Proteo c descrivono processi magmatici, oppure risentono della silice presente nella somma?',
        narrative=[
            'Le colate di Proteo c appartengono a due serie magmatiche, una toleiitica e una calcalcalina. Per 100 campioni il laboratorio fornisce le percentuali in peso di SiO2, Al2O3, FeO, MgO, CaO, Na2O e K2O, richiuse a 100.',
            'F. Chayes ha descritto gli effetti della somma costante sulle correlazioni fra le variabili di una composizione, e J. Aitchison ha proposto di analizzare le composizioni attraverso i logaritmi dei rapporti fra le parti. Nel generatore la differenziazione magmatica aumenta silice e potassio e riduce ferro, magnesio e calcio, con un fattore comune entro ciascuna serie.',
            'L’indagine confronta le correlazioni fra ossidi con e senza silice, usa il diagramma AFM, che riporta alcali, ferro e magnesio, e confronta le due serie con il bilancio fra alcali e ferro più magnesio.',
        ],
        steps=[
            'Confronta la correlazione fra FeO e CaO nella serie toleiitica con e senza SiO2.',
            'Verifica che la varianza di ln(FeO/CaO) resti la stessa nelle due chiusure.',
            'Confronta il bilancio delle due serie e i loro centri nel diagramma AFM.',
        ],
        limitations=['Campione sintetico: la differenziazione è descritta da un solo fattore lineare nei logaritmi, mentre la cristallizzazione frazionata reale cambia i minerali che si separano lungo la serie.'],
        sources=[dict(label='Chayes 1960 · On correlation between variables of constant sum, Journal of Geophysical Research 65', url='https://doi.org/10.1029/JZ065i012p04185')],
        names=dict(campione='Analisi degli ossidi maggiori', unita='percentuale in peso', parti='"SiO2", "Al2O3", "FeO", "MgO", "CaO", "Na2O", "K2O"', esclusa='SiO2',
                   G1='toleiitica', G2='calcalcalina', a='FeO', b='CaO', bil='alcali contro ferro e magnesio', num='"Na2O", "K2O"', den='"FeO", "MgO"',
                   e1='Na2O + K2O', e2='MgO', e3='FeO', t1='A (Na2O + K2O)', t2='M (MgO)', t3='F (FeO)'),
        variants=[dict(composizione='sottocomposizione'), dict(centro='geometrico')],
        observe={'3': 'Nel diagramma AFM la serie toleiitica si colloca più vicino al vertice del ferro e la calcalcalina verso gli alcali; togliendo la silice, le correlazioni fra FeO, MgO e CaO si indeboliscono molto, mentre quelle fra alcali e Al2O3 crescono. I bilanci delle due serie sono ben separati.'},
        interpretation=[
            'Nella serie toleiitica FeO e CaO hanno correlazione [[v0|Correlazione fra FeO e CaO nella composizione completa]] nella composizione completa e [[v0|Correlazione fra FeO e CaO nella sottocomposizione]] senza SiO2, mentre la varianza di ln(FeO/CaO) resta [[v0|Varianza di ln(FeO/CaO) nella composizione completa]] in entrambe. La correlazione alta della composizione completa riflette in gran parte la variazione della silice, che sottrae o cede spazio a tutti gli altri ossidi insieme; la varianza del log-rapporto descrive l’associazione fra i due ossidi indipendentemente dalle altre parti.',
            'Il bilancio fra alcali e ferro più magnesio vale in media [[v0|Bilancio medio in toleiitica]] nella serie toleiitica e [[v0|Bilancio medio in calcalcalina]] in quella calcalcalina, con una differenza di [[v0|Differenza di bilancio calcalcalina meno toleiitica]] e intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]]: nel diagramma AFM le due serie occupano regioni distinte, come atteso per serie con diverso arricchimento in ferro. Il bilancio coinvolge soltanto alcali, ferro e magnesio, e resta identico togliendo la silice.',
            'Nei centri aritmetici FeO vale [[v0|FeO nel centro di toleiitica [%]]]% nella serie toleiitica e [[v0|FeO nel centro di calcalcalina [%]]]% in quella calcalcalina, nei centri geometrici [[v2|FeO nel centro di toleiitica [%]]]% e [[v2|FeO nel centro di calcalcalina [%]]]%: con variazioni relative piccole i due centri quasi coincidono. Togliendo SiO2 le stesse percentuali diventano [[v1|FeO nel centro di toleiitica [%]]]% e [[v1|FeO nel centro di calcalcalina [%]]]%, e le percentuali di composizioni con parti diverse smettono di essere confrontabili.',
        ],
        gen=dict(gruppi=['toleiitica', 'calcalcalina'], prefissi=['T', 'C'], n=[50, 50], parti=['SiO2', 'Al2O3', 'FeO', 'MgO', 'CaO', 'Na2O', 'K2O'],
                 medie=[[3.912, 2.639, 2.485, 1.946, 2.398, 0.916, -0.916], [4.06, 2.833, 1.946, 1.386, 1.946, 1.253, 0.405]],
                 sdlog=[0.02, 0.05, 0.08, 0.12, 0.08, 0.08, 0.15], carichi=[0.06, 0.02, -0.15, -0.35, -0.2, 0.08, 0.35],
                 totale=100, tot_sd=0, cifre=2, limiti=[0, 0, 0, 0, 0, 0, 0.05]),
        columns=dict(COLS, gruppo='serie: toleiitica oppure calcalcalina', SiO2='SiO2, percentuale in peso', Al2O3='Al2O3, percentuale in peso',
                     FeO='ferro totale espresso come FeO, percentuale in peso', MgO='MgO, percentuale in peso', CaO='CaO, percentuale in peso',
                     Na2O='Na2O, percentuale in peso', K2O='K2O, percentuale in peso; −0,05 indica un valore sotto 0,05'),
        dataset='Campione sintetico di 100 analisi di ossidi maggiori di due serie magmatiche',
        processing=['Log-composizioni normali con medie ln(50, 14, 12, 7, 11, 2,5, 0,4) nella serie toleiitica e ln(58, 17, 7, 4, 7, 3,5, 1,5) in quella calcalcalina.',
                    'Fattore comune di differenziazione con carichi 0,06, 0,02, −0,15, −0,35, −0,2, 0,08 e 0,35; deviazioni standard logaritmiche da 0,02 a 0,15.',
                    'Chiusura a 100, arrotondamento a 0,01 e K2O sotto 0,05% scritto come −0,05.'],
        limits=['Nessun ossido minore, nessuna perdita al fuoco.'],
    ),
    'M17-e': dict(
        planet='Proteo e', family='volcanic', seed=17051,
        title='Il rapporto fra zolfo e carbonio nei gas delle fumarole di Proteo e',
        question='I gas delle fumarole dei due campi di Proteo e differiscono nel rapporto fra zolfo e carbonio, e perché CO2 e SO2 sembrano crescere insieme?',
        narrative=[
            'Due campi di fumarole di Proteo e, a nord e a sud del cratere, sono stati campionati 40 volte ciascuno. Le analisi danno le percentuali molari di H2O, CO2, SO2, H2S e HCl.',
            'Nei gas vulcanici il vapore acqueo è di solito il componente più abbondante, seguito da anidride carbonica e anidride solforosa. Nel generatore la quantità complessiva dei gas secchi varia da un campione all’altro con un fattore comune a tutte le specie secche, e il campo sud ha meno zolfo rispetto al carbonio.',
            'Le analisi dei gas si riportano spesso anche come composizione secca, senza vapore. L’indagine confronta le correlazioni nelle due chiusure e stima la differenza fra i campi con il bilancio fra le specie dello zolfo e l’anidride carbonica.',
        ],
        steps=[
            'Leggi la correlazione fra CO2 e SO2 nel campo nord con e senza vapore.',
            'Confronta il bilancio fra zolfo e carbonio dei due campi e il suo intervallo.',
            'Confronta i centri aritmetico e geometrico della CO2.',
        ],
        limitations=['Campione sintetico: le analisi reali dei gas di fumarola includono anche idrogeno, monossido di carbonio e altre specie minori.'],
        sources=[dict(label='McGee e Gerlach 1995 · Volcanic gas, USGS Open-File Report 95-85', url='https://doi.org/10.3133/ofr9585')],
        names=dict(campione='Analisi dei gas delle fumarole', unita='percentuale molare', parti='"H2O", "CO2", "SO2", "H2S", "HCl"', esclusa='H2O',
                   G1='nord', G2='sud', a='CO2', b='SO2', bil='zolfo contro carbonio', num='"SO2", "H2S"', den='"CO2"',
                   e1='CO2', e2='SO2', e3='H2S', t1='CO2', t2='SO2', t3='H2S'),
        variants=[dict(composizione='sottocomposizione'), dict(centro='geometrico')],
        observe={'3': 'Nel diagramma ternario i due campi sono vicini, con il campo sud spostato verso la CO2; nella composizione completa tutte le coppie di gas secchi hanno correlazioni positive, che senza vapore diventano negative o vicine a zero. I bilanci dei due campi sono separati.'},
        interpretation=[
            'Nel campo nord CO2 e SO2 hanno correlazione [[v0|Correlazione fra CO2 e SO2 nella composizione completa]] nella composizione completa e [[v0|Correlazione fra CO2 e SO2 nella sottocomposizione]] nella composizione secca, mentre la varianza di ln(CO2/SO2) vale [[v0|Varianza di ln(CO2/SO2) nella composizione completa]] in entrambe. Nel generatore la quantità complessiva dei gas secchi varia con un fattore comune: quando il vapore diminuisce, tutte le specie secche aumentano insieme, e la correlazione positiva descrive la diluizione da parte del vapore. Nella composizione secca il fattore scompare dai rapporti, e la correlazione negativa riflette la chiusura delle parti rimaste.',
            'Il bilancio fra le specie dello zolfo e la CO2 vale in media [[v0|Bilancio medio in nord]] a nord e [[v0|Bilancio medio in sud]] a sud; la differenza, [[v0|Differenza di bilancio sud meno nord]], ha intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]] e indica nel campo sud meno zolfo rispetto al carbonio. Il bilancio esclude il vapore, per cui resta identico nella composizione secca e prescinde dalla diluizione.',
            'Nel campo nord la CO2 vale [[v0|CO2 nel centro di nord [%]]]% nel centro aritmetico, [[v2|CO2 nel centro di nord [%]]]% in quello geometrico e [[v1|CO2 nel centro di nord [%]]]% nella composizione secca. Le percentuali di composizioni con parti diverse non sono confrontabili, mentre i rapporti fra i gas secchi restano gli stessi in entrambe.',
        ],
        gen=dict(gruppi=['nord', 'sud'], prefissi=['N', 'S'], n=[40, 40], parti=['H2O', 'CO2', 'SO2', 'H2S', 'HCl'],
                 medie=[[4.522, 1.609, 0.405, 0.182, -1.204], [4.533, 1.609, -0.693, 0.0, -1.897]], sdlog=[0.0, 0.15, 0.2, 0.2, 0.3],
                 carichi=[0, 0.5, 0.5, 0.5, 0.5], totale=100, tot_sd=0, cifre=2, limiti=[0, 0, 0, 0, 0.05]),
        columns=dict(COLS, gruppo='campo di fumarole: nord oppure sud', H2O='H2O, percentuale molare', CO2='CO2, percentuale molare',
                     SO2='SO2, percentuale molare', H2S='H2S, percentuale molare', HCl='HCl, percentuale molare; −0,05 indica un valore sotto 0,05'),
        dataset='Campione sintetico di 80 analisi di gas di due campi di fumarole',
        processing=['Log-composizioni normali con medie ln(92; 5; 1,5; 1,2; 0,3) nel campo nord e ln(93; 5; 0,5; 1,0; 0,15) nel campo sud, per H2O, CO2, SO2, H2S e HCl.',
                    'Fattore comune con carico 0,5 su tutte le specie secche e deviazioni standard logaritmiche indipendenti 0,15, 0,2, 0,2 e 0,3.',
                    'Chiusura a 100, arrotondamento a 0,01 e HCl sotto 0,05% scritto come −0,05.'],
        limits=['Nessuna reazione fra le specie durante il campionamento, nessuna contaminazione atmosferica.'],
    ),
    'M17-f': dict(
        planet='Proteo f', family='acid', seed=17061,
        title='Metalli sotto il limite di rivelabilità nelle acque acide di Proteo f',
        question='Quanto è più povera di zinco e rame, rispetto a calcio e magnesio, l’acqua del lago di miniera di Proteo f rispetto al drenaggio della galleria, e quanto dipende la risposta dai valori sotto il limite di rivelabilità?',
        narrative=[
            'Una miniera di solfuri abbandonata di Proteo f scarica acqua acida da una galleria e alimenta un lago nella vecchia cava. Per 35 campioni di ciascun ambiente il laboratorio misura in mg/L solfato, ferro, alluminio, calcio, magnesio, zinco e rame; nel lago molti valori di zinco e rame cadono sotto i limiti di rivelabilità, 4 e 0,6 mg/L.',
            'D. K. Nordstrom e J. W. Ball ricordano che l’ossidazione di solfuri come pirite, sfalerite e calcopirite produce alte concentrazioni di ferro, zinco e rame, oltre a solfato e ioni idrogeno, e ferro, alluminio e solfato sono i principali costituenti disciolti del drenaggio acido. J. A. Martín-Fernández e colleghi hanno confrontato metodi compositivi per le concentrazioni sotto il limite di rivelabilità, fra cui la sostituzione moltiplicativa.',
            'L’indagine confronta la composizione completa con quella dei soli cationi, senza solfato, e misura come il bilancio fra metalli e calcio più magnesio cambi con la frazione del limite assegnata ai valori sotto il limite.',
        ],
        steps=[
            'Leggi il numero di valori sotto il limite e la differenza di bilancio fra lago e galleria.',
            'Ripeti la stima con frazioni del limite pari a 0,1 e a 1.',
            'Confronta la correlazione fra Fe e Ca nella galleria con e senza solfato.',
        ],
        limitations=['Campione sintetico: la concentrazione totale varia in modo lognormale e i campioni sono indipendenti, mentre le acque reali seguono le piene e le stagioni.'],
        sources=[
            dict(label='Nordstrom e Ball 1985 · Toxic element composition of acid mine waters from sulfide ore deposits, IMWA', url='https://imwa.info/docs/imwa_1985/IMWA1985_Nordstrom_749.pdf'),
            dict(label='USGS 2020 · Geochemical modeling of iron and aluminum precipitation during mixing and neutralization of acid mine drainage', url='https://www.usgs.gov/publications/geochemical-modeling-iron-and-aluminum-precipitation-during-mixing-and-neutralization'),
            dict(label='Martín-Fernández, Palarea-Albaladejo e Barceló-Vidal 2011 · Técnicas composicionales para concentraciones geoquímicas por debajo del límite de detección, Boletín Geológico y Minero 122', url='https://info.igme.es/media/boletin/2011/122_4/Articulo_4.pdf'),
        ],
        names=dict(campione='Analisi delle acque', unita='mg/L', parti='"SO4", "Fe", "Al", "Ca", "Mg", "Zn", "Cu"', esclusa='SO4',
                   G1='galleria', G2='lago', a='Fe', b='Ca', bil='metalli contro calcio e magnesio', num='"Zn", "Cu"', den='"Ca", "Mg"',
                   e1='Fe', e2='Al', e3='Ca + Mg', t1='Fe', t2='Al', t3='Ca + Mg'),
        variants=[dict(composizione='sottocomposizione'), dict(fattore=0.1), dict(fattore=1), dict(centro='geometrico')],
        observe={'3': 'Nel diagramma ternario le acque della galleria si spostano verso il ferro e quelle del lago verso calcio e magnesio. Togliendo il solfato le correlazioni del ferro con le altre parti diventano più negative, e nel lago i campioni con valori sostituiti si mescolano agli altri nella distribuzione dei bilanci.'},
        interpretation=[
            'Nel lago [[v0|Valori sotto il limite]] valori sono sotto il limite, 18 di zinco e 15 di rame su 35 campioni. Il bilancio fra metalli e calcio più magnesio vale in media [[v0|Bilancio medio in lago]] nel lago e [[v0|Bilancio medio in galleria]] nella galleria, con una differenza di [[v0|Differenza di bilancio lago meno galleria]] e intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]]. Con un decimo del limite la differenza diventa [[v2|Differenza di bilancio lago meno galleria]], con il limite intero [[v3|Differenza di bilancio lago meno galleria]]: gli intervalli di queste due scelte non si sovrappongono, e la sostituzione sposta la stima oltre la sua incertezza statistica.',
            'Il segno della differenza resta lo stesso con ogni frazione: il lago contiene molto meno zinco e rame rispetto a calcio e magnesio. Una frazione più bassa rende più piccoli i valori sostituiti e allontana i campioni del lago, per cui la scelta va dichiarata insieme al risultato; i metodi basati su modelli dei log-rapporti, come quelli del pacchetto zCompositions, stimano un valore diverso per ogni campione.',
            'Nella galleria la correlazione fra Fe e Ca vale [[v0|Correlazione fra Fe e Ca nella composizione completa]] nella composizione completa e [[v0|Correlazione fra Fe e Ca nella sottocomposizione]] senza solfato, mentre la varianza di ln(Fe/Ca) resta [[v0|Varianza di ln(Fe/Ca) nella composizione completa]] in entrambe. Il bilancio non contiene il solfato e resta identico nella composizione dei soli cationi, una proprietà che le correlazioni fra proporzioni non possiedono.',
        ],
        gen=dict(gruppi=['galleria', 'lago'], prefissi=['G', 'L'], n=[35, 35], parti=['SO4', 'Fe', 'Al', 'Ca', 'Mg', 'Zn', 'Cu'],
                 medie=[[8.006, 6.397, 5.011, 5.298, 4.787, 3.689, 2.079], [7.09, 3.689, 4.094, 5.521, 5.011, 0.405, -1.386]],
                 sdlog=[0.1, 0.3, 0.25, 0.2, 0.2, 0.5, 0.6], carichi=[0, 0, 0, 0, 0, 0, 0], totale=4000, tot_sd=0.4, cifre=2,
                 limiti=[0, 0, 0, 0, 0, 4, 0.6]),
        columns=dict(COLS, gruppo='ambiente: galleria oppure lago', SO4='solfato, mg/L', Fe='ferro, mg/L', Al='alluminio, mg/L', Ca='calcio, mg/L',
                     Mg='magnesio, mg/L', Zn='zinco, mg/L; −4 indica un valore sotto 4', Cu='rame, mg/L; −0,6 indica un valore sotto 0,6'),
        dataset='Campione sintetico di 70 analisi di acque acide di miniera',
        processing=['Log-composizioni normali con medie ln(3000, 600, 150, 200, 120, 40, 8) nella galleria e ln(1200, 40, 60, 250, 150, 1,5, 0,25) nel lago, per SO4, Fe, Al, Ca, Mg, Zn e Cu.',
                    'Deviazioni standard logaritmiche da 0,1 a 0,6; chiusura a una concentrazione totale di 4000 mg/L moltiplicata per un fattore lognormale con deviazione standard logaritmica 0,4.',
                    'Arrotondamento a 0,01 mg/L; zinco sotto 4 mg/L e rame sotto 0,6 mg/L scritti come −4 e −0,6.'],
        limits=['Nessuna speciazione, nessun bilancio ionico, nessuna dipendenza temporale.'],
    ),
}
