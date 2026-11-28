# M03 · Visualizzazione: scala, geometria del grafico e confronto di gruppi con valori asimmetrici.
CODE = r"""# Misure di {{yname}} per {{gname}}: valori positivi distribuiti su più ordini di grandezza.
d <- data.frame(gruppo = factor(observations${{g}}, levels = {{livelli}}), valore = observations${{y}})
stopifnot(all(d$valore > 0), !anyNA(d$gruppo), nlevels(d$gruppo) >= 2)
asimmetria <- function(x) mean((x - mean(x))^3) / sd(x)^3
sintesi <- do.call(rbind, lapply(split(d, d$gruppo), function(s) data.frame(
  gruppo = as.character(s$gruppo[1]), misure = nrow(s), mediana = median(s$valore),
  q1 = unname(quantile(s$valore, 0.25)), q3 = unname(quantile(s$valore, 0.75)),
  asimmetria_lineare = asimmetria(s$valore), asimmetria_log = asimmetria(log10(s$valore)))))

# Test di Kruskal-Wallis sui ranghi: il risultato non dipende dalla scala scelta per il grafico.
kw <- kruskal.test(valore ~ gruppo, data = d)
alta <- which.max(sintesi$mediana)
bassa <- which.min(sintesi$mediana)
relativa <- (sintesi$q3 - sintesi$q1) / sintesi$mediana
omogeneo <- which.min(relativa)
metrics <- metric(
  "Misure" = nrow(d),
  "Gruppi" = nrow(sintesi),
  "Gruppo con la mediana più alta" = sintesi$gruppo[alta],
  "Mediana più alta [{{unit}}]" = f(sintesi$mediana[alta]),
  "Gruppo con la mediana più bassa" = sintesi$gruppo[bassa],
  "Mediana più bassa [{{unit}}]" = f(sintesi$mediana[bassa]),
  "Rapporto fra le mediane estreme" = f(sintesi$mediana[alta] / sintesi$mediana[bassa]),
  "Gruppo con la dispersione relativa più bassa" = sintesi$gruppo[omogeneo],
  "Scarto interquartile su mediana più basso" = f(relativa[omogeneo], 2),
  "Asimmetria media nella scala lineare" = f(mean(sintesi$asimmetria_lineare), 2),
  "Asimmetria media nella scala logaritmica" = f(mean(sintesi$asimmetria_log), 2),
  "Statistica di Kruskal-Wallis" = f(unname(kw$statistic)),
  "Valore p di Kruskal-Wallis" = format(kw$p.value, digits = 3)
)
data <- sintesi
data[, 3:7] <- round(data[, 3:7], 3)

# Rappresentazione scelta, nella scala scelta, e funzione di ripartizione empirica di ogni gruppo.
logscala <- p$scala == "logaritmica"
colori <- setNames(rep(col_geo, length.out = nlevels(d$gruppo)), levels(d$gruppo))
g1 <- switch(p$geometria,
  scatole = ggplot(d, aes(x = gruppo, y = valore)) + geom_boxplot(fill = col_geo[1], alpha = 0.35, outlier.colour = col_geo[2]),
  punti = ggplot(d, aes(x = gruppo, y = valore)) + geom_jitter(width = 0.18, height = 0, colour = col_geo[1], alpha = 0.6, size = 1.8),
  istogrammi = ggplot(d, aes(x = valore)) + geom_histogram(bins = 25, fill = col_geo[1], colour = NA) + facet_wrap(~gruppo, ncol = 1),
  densita = ggplot(d, aes(x = valore, colour = gruppo)) + geom_density(linewidth = 1) + scale_colour_manual(values = colori))
verticale <- p$geometria %in% c("scatole", "punti")
if (logscala) g1 <- g1 + (if (verticale) scale_y_log10() else scale_x_log10())
g1 <- g1 + labs(title = "{{titolo1}}", subtitle = paste("Rappresentazione:", p$geometria, "· scala", p$scala),
                x = if (verticale) NULL else "{{ylab}}", y = if (verticale) "{{ylab}}" else "Frequenza")
g2 <- ggplot(d, aes(x = valore, colour = gruppo)) + stat_ecdf(linewidth = 1) +
  scale_colour_manual(values = colori) +
  labs(title = "Funzione di ripartizione empirica", subtitle = "Quota delle misure minori o uguali a ciascun valore",
       x = "{{ylab}}", y = "Quota cumulata")
if (logscala) g2 <- g2 + scale_x_log10()
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M03',
    prerequisites=['M01', 'M03'],
    preparation='Mediana e quartili, istogrammi e diagrammi a scatola, logaritmi in base 10, idea di test di ipotesi.',
    formula=r'\begin{gathered}\hat F_g(x)=\frac{1}{n_g}\sum_{i\in g}\mathbf 1(x_i\le x)\\ H=\frac{12}{N(N+1)}\sum_g n_g\,\bar R_g^{\,2}-3(N+1)\end{gathered}',
    formulaExplanation='F̂_g è la funzione di ripartizione empirica del gruppo g, la quota delle sue n_g misure non superiori a x. H è la statistica di Kruskal-Wallis: R̄_g è il rango medio delle misure del gruppo g fra tutte le N misure. Una trasformazione crescente come il logaritmo lascia invariati i ranghi, quindi anche H.',
    controls=[
        dict(key='scala', type='select', label='Scala dei valori', value='lineare',
             options=[dict(value='lineare', label='Lineare'), dict(value='logaritmica', label='Logaritmica')]),
        dict(key='geometria', type='select', label='Rappresentazione', value='scatole',
             options=[dict(value='scatole', label='Diagrammi a scatola'), dict(value='punti', label='Punti sparsi'),
                      dict(value='istogrammi', label='Istogrammi per gruppo'), dict(value='densita', label='Densità sovrapposte')]),
    ],
    code=CODE,
    limitations=['Il test di Kruskal-Wallis indica che almeno un gruppo differisce dagli altri; per stabilire quali coppie differiscono servono confronti successivi con una correzione per i test multipli.'],
    sources=[
        dict(label='R · documentazione di kruskal.test', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/kruskal.test.html'),
        dict(label='ggplot2 · scale di posizione continue e trasformazioni', url='https://ggplot2.tidyverse.org/reference/scale_continuous.html'),
    ],
    reading='Con la scala [[p.scala]] e la rappresentazione [[p.geometria]], le [[Misure]] misure mostrano la mediana più alta in [[Gruppo con la mediana più alta]], [[Mediana più alta [{{unit}}]]] {{unit}}, e la più bassa in [[Gruppo con la mediana più bassa]], [[Mediana più bassa [{{unit}}]]] {{unit}}: un rapporto di [[Rapporto fra le mediane estreme]]. L’asimmetria media vale [[Asimmetria media nella scala lineare]] nei valori originali e [[Asimmetria media nella scala logaritmica]] nei logaritmi. Il test di Kruskal-Wallis dà H = [[Statistica di Kruskal-Wallis]] e p = [[Valore p di Kruskal-Wallis]], indipendenti dalla scala.',
    variants=[dict(scala='logaritmica')],
    guide=dict(
        introduction='La scelta della scala e della rappresentazione decide che cosa un grafico rende visibile. La soluzione riassume ogni gruppo con mediana, quartili e asimmetria, confronta i gruppi con un test sui ranghi e costruisce la rappresentazione scelta insieme alla funzione di ripartizione empirica, che mostra tutte le misure senza raggrupparle in classi.',
        hints=[
            'Se i valori di un gruppo vanno da 1 a 300, quale parte del diagramma a scatola occupano i valori bassi nella scala lineare?',
            'Che cosa misura l’asimmetria, e perché il logaritmo la riduce quando i valori seguono una distribuzione lognormale?',
            'Il logaritmo cambia l’ordine delle misure? Che cosa implica per un test basato sui ranghi?',
        ],
        stages=[
            dict(title='Riassumere i gruppi', blocks=[0],
                 explanation='Il codice ordina i gruppi come nella realtà fisica, verifica che i valori siano positivi e, per ciascun gruppo, calcola numero di misure, mediana, primo e terzo quartile e asimmetria, sia dei valori sia dei loro logaritmi. L’asimmetria è il terzo momento centrato diviso per il cubo della deviazione standard: vale zero per una distribuzione simmetrica.',
                 observe='Le misure sono [[v0|Misure]], distribuite in [[v0|Gruppi]] gruppi.'),
            dict(title='Confrontare i gruppi', blocks=[1],
                 explanation='kruskal.test confronta i ranghi delle misure fra i gruppi. Il codice individua i gruppi con la mediana più alta e più bassa, ne calcola il rapporto e cerca il gruppo con la dispersione relativa più bassa, misurata dallo scarto interquartile diviso per la mediana.',
                 observe='La mediana più alta appartiene a [[v0|Gruppo con la mediana più alta]], [[v0|Mediana più alta [{{unit}}]]] {{unit}}, la più bassa a [[v0|Gruppo con la mediana più bassa]], [[v0|Mediana più bassa [{{unit}}]]] {{unit}}. Il test dà H = [[v0|Statistica di Kruskal-Wallis]] e p = [[v0|Valore p di Kruskal-Wallis]].'),
            dict(title='Rappresentare le distribuzioni', blocks=[2],
                 explanation='switch costruisce la rappresentazione scelta: diagrammi a scatola, punti sparsi, istogrammi per gruppo o densità sovrapposte. Nella scala logaritmica l’asse dei valori usa scale_y_log10 oppure scale_x_log10, a seconda dell’orientamento. stat_ecdf disegna per ogni gruppo la funzione di ripartizione empirica.',
                 observe=''),
        ],
        interpretation=['L’asimmetria media passa da [[v0|Asimmetria media nella scala lineare]] nei valori originali a [[v1|Asimmetria media nella scala logaritmica]] nei logaritmi, mentre statistica e valore p del test restano identici nelle due scale, perché il logaritmo conserva l’ordine delle misure.'],
        alternatives=[
            'Un diagramma a violino combina il diagramma a scatola con la densità; con pochi dati per gruppo i punti sparsi restano la rappresentazione più trasparente.',
            'Per confrontare i gruppi a due a due si usa il test di Wilcoxon con la correzione di Holm per i confronti multipli.',
        ],
        pitfalls=[
            'Nella scala lineare un diagramma a scatola di valori lognormali schiaccia i gruppi bassi contro lo zero e mostra come anomale molte misure regolari della coda destra.',
            'La densità stimata dipende dalla larghezza della finestra di lisciamento e può suggerire valori negativi per grandezze positive quando la scala è lineare.',
            'Un valore p molto piccolo indica che le differenze fra i gruppi difficilmente nascono dal caso; la loro entità si legge nelle mediane e nei quartili.',
        ],
    ),
)

WORLDS = {
    'M03-e': dict(
        planet='Lyra e', family='swamp', seed=3035,
        title='Il metano disciolto nelle pozze palustri di Lyra e',
        question='In quale stagione le pozze di Lyra e contengono più metano disciolto, e quale rappresentazione mostra correttamente differenze di un fattore cento?',
        narrative=[
            'Nelle zone umide la decomposizione della materia organica senza ossigeno produce metano, che in parte si scioglie nell’acqua e in parte sfugge in atmosfera. Le concentrazioni nelle pozze variano di diversi ordini di grandezza nel giro di poche settimane e da un punto all’altro della stessa pozza, per effetto della temperatura, della profondità e della stratificazione dell’acqua.',
            'Le paludi di Lyra e sono state campionate in quattro stagioni, con 40 prelievi per stagione. Nel generatore le concentrazioni seguono distribuzioni lognormali con mediane da 2 µmol/L in inverno a 35 µmol/L in estate; un prelievo su venti cade in un punto caldo, dove la concentrazione è da 3 a 16 volte più alta.',
            'L’indagine confronta le stagioni con diverse rappresentazioni nelle due scale e con un test sui ranghi, per distinguere ciò che dipende dai dati da ciò che dipende dalla scelta del grafico.',
        ],
        steps=[
            'Osserva i diagrammi a scatola nella scala lineare e individua le stagioni con valori schiacciati contro lo zero.',
            'Passa alla scala logaritmica e confronta l’asimmetria media nelle due scale.',
            'Confronta statistica e valore p di Kruskal-Wallis nelle due scale e spiega perché coincidono.',
        ],
        limitations=['Campione sintetico: prelievi indipendenti, senza la correlazione fra punti vicini della stessa pozza e fra date ravvicinate.'],
        sources=[
            dict(label='Frontiers in Earth Science 2021 · Metano disciolto in 41 pozze del delta della Lena', url='https://www.frontiersin.org/articles/10.3389/feart.2021.617662/pdf'),
            dict(label='Limnology and Oceanography 2023 · Variabilità di CO₂ e metano in stagni temperati (NSF PAR)', url='https://par.nsf.gov/servlets/purl/10433080'),
        ],
        names=dict(yname='metano disciolto', gname='stagione', g='stagione', y='metano_umolL', unit='µmol/L',
                   livelli='c("inverno", "primavera", "estate", "autunno")', titolo1='Metano disciolto nelle pozze per stagione', ylab='Metano disciolto [µmol/L]'),
        observe={'2': 'Nella scala lineare i diagrammi a scatola dell’inverno e della primavera sono schiacciati in basso e le misure estive più alte appaiono come valori anomali; nella scala logaritmica le quattro scatole hanno ampiezze simili e la crescita verso l’estate è leggibile.'},
        interpretation=['L’estate ha la mediana più alta, [[v0|Mediana più alta [µmol/L]]] µmol/L, l’inverno la più bassa, [[v0|Mediana più bassa [µmol/L]]] µmol/L: un rapporto di [[v0|Rapporto fra le mediane estreme]]. Una differenza di questo ordine si legge soltanto in una scala logaritmica, dove la distanza fra due valori dipende dal loro rapporto.'],
        gen=dict(gruppi=['inverno', 'primavera', 'estate', 'autunno'], n=[40, 40, 40, 40], mediane=[2, 8, 35, 15], sd=[0.45, 0.5, 0.45, 0.5], estremi=0.05, prefisso='CH'),
        columns=dict(campione='identificativo del prelievo', stagione='stagione del prelievo', metano_umolL='concentrazione di metano disciolto, µmol/L'),
        dataset='Campione sintetico di 160 prelievi di metano disciolto in quattro stagioni',
        processing=['Concentrazioni lognormali con mediane 2, 8, 35 e 15 µmol/L e deviazioni standard in log10 fra 0,45 e 0,5.', 'Il 5% dei prelievi moltiplicato per un fattore fra 10^0,5 e 10^1,2, come i punti caldi di produzione.'],
        limits=['Nessuna dipendenza dalla profondità, dalla temperatura o dalla pozza campionata.'],
    ),
    'M03-f': dict(
        planet='Lyra f', family='desert', seed=3036,
        title='La granulometria delle dune lineari di Lyra f',
        question='In quale posizione delle dune di Lyra f la sabbia è più grossolana e meglio classata, e come si confrontano i diametri sulla scala dei sedimentologi?',
        narrative=[
            'I sedimentologi descrivono il diametro dei granuli con la scala φ introdotta da W. C. Krumbein nel 1934, il logaritmo in base 2 del diametro in millimetri cambiato di segno: un passo di un’unità φ corrisponde a un raddoppio del diametro. Sulle dune lineari del deserto del Kalahari la sabbia diventa più grossolana e meglio classata passando dall’interduna alla cresta.',
            'Sulle dune lineari di Lyra f sono stati raccolti 30 campioni in ciascuna di quattro posizioni: interduna, versante sopravento, cresta e versante sottovento. Per ogni campione il dato è il diametro mediano dei granuli in millimetri. Nel generatore i campioni di cresta sono i più grossolani e i più omogenei.',
            'L’indagine confronta le posizioni con diverse rappresentazioni, in scala lineare e logaritmica, e misura la classazione con lo scarto interquartile relativo.',
        ],
        steps=[
            'Individua la posizione con la mediana più alta e quella con la dispersione relativa più bassa.',
            'Confronta i diagrammi a scatola nelle due scale e valuta se la scala cambia la lettura.',
            'Leggi nella funzione di ripartizione empirica la quota di campioni di cresta sotto 0,25 mm.',
        ],
        limitations=['Campione sintetico: diametri mediani lognormali senza bimodalità; le sabbie eoliche reali possono mescolare popolazioni di granuli fini e grossolani.'],
        sources=[
            dict(label='Wikipedia · Grain size e scala φ di Krumbein', url='https://en.wikipedia.org/wiki/Grain_size'),
            dict(label='Journal of Sedimentary Research · Granulometria delle dune lineari del Kalahari', url='https://archives.datapages.com/data/sepm/journals/v55-58/data/056/056003/0395.htm'),
            dict(label='Variazioni granulometriche su una duna longitudinale e su un barcano, 1986', url='https://the-eis.com/elibrary/search/14245'),
        ],
        names=dict(yname='diametro mediano dei granuli', gname='posizione sulla duna', g='posizione', y='diametro_mm', unit='mm',
                   livelli='c("interduna", "sopravento", "cresta", "sottovento")', titolo1='Diametro mediano dei granuli per posizione', ylab='Diametro mediano [mm]'),
        observe={'2': 'I diametri vanno da 0,06 a 0,86 mm. La scala logaritmica, equivalente alla scala φ, distende soprattutto l’interduna, che contiene sia i granuli più fini sia i più grossolani; nella funzione di ripartizione la curva della cresta è la più ripida, segno di una classazione migliore.'},
        interpretation=['La cresta ha la mediana più alta, [[v0|Mediana più alta [mm]]] mm, e lo scarto interquartile relativo più basso, [[v0|Scarto interquartile su mediana più basso]]: la sabbia di cresta è la più grossolana e la meglio classata, come sulle dune lineari del Kalahari. Su altre dune, come i barcani e le dune longitudinali del Namib, la mediana diminuisce verso la cresta: la relazione dipende dal tipo di duna.'],
        gen=dict(gruppi=['interduna', 'sopravento', 'cresta', 'sottovento'], n=[30, 30, 30, 30], mediane=[0.16, 0.2, 0.28, 0.23], sd=[0.22, 0.14, 0.06, 0.1], estremi=0, prefisso='S'),
        columns=dict(campione='identificativo del campione', posizione='posizione sulla duna', diametro_mm='diametro mediano dei granuli, mm'),
        dataset='Campione sintetico di 120 diametri mediani di sabbia in quattro posizioni di dune lineari',
        processing=['Diametri mediani lognormali con mediane 0,16, 0,20, 0,28 e 0,23 mm.', 'Deviazioni standard in log10 di 0,22, 0,14, 0,06 e 0,10: la cresta è la posizione meglio classata.'],
        limits=['Un solo valore per campione; nessuna curva granulometrica completa.'],
    ),
}
