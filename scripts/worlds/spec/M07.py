# M07 · Regressione: leggi di potenza stimate nel piano dei logaritmi.
CODE = r"""# Coppie {{xname}} e {{yname}}: entrambe positive e distribuite su più ordini di grandezza;
# si conservano le osservazioni fino al valore massimo scelto {{xdel}}.
d <- data.frame(x = observations${{x}}, y = observations${{y}})
stopifnot(all(d$x > 0), all(d$y > 0))
d <- d[d$x <= p$xmax, ]
stopifnot(nrow(d) >= 10)
logscala <- p$scala == "logaritmica"
d$X <- if (logscala) log10(d$x) else d$x
d$Y <- if (logscala) log10(d$y) else d$y

# Minimi quadrati su tutte le coppie; la distanza di Cook misura quanto ciascuna osservazione
# sposta la retta, e la soglia 4/n segnala quelle influenti.
fit_tutte <- lm(Y ~ X, data = d)
d$cook <- cooks.distance(fit_tutte)
d$influente <- d$cook > 4 / nrow(d)
usate <- if (p$influenti == "escluse") d[!d$influente, ] else d
fit <- lm(Y ~ X, data = usate)
s <- summary(fit)$coefficients

# Previsione con intervallo al 95% nel valore scelto. Nel piano dei logaritmi la retta stima la
# mediana: il fattore di Duan, media di 10 elevato ai residui, la riporta alla media.
nuovo <- data.frame(X = if (logscala) log10(p$x0) else p$x0)
pr <- predict(fit, nuovo, interval = "prediction", level = 0.95)
duan <- if (logscala) mean(10^residuals(fit)) else 1
if (logscala) pr <- 10^pr
metrics <- metric(
  "Osservazioni usate" = nrow(usate),
  "Pendenza" = f(s[2, 1]),
  "Errore standard della pendenza" = f(s[2, 2], 2),
  "R quadro" = f(summary(fit)$r.squared),
  "Osservazioni influenti" = sum(d$influente),
  "{{yprev}}" = f(pr[1]),
  "Limite inferiore al 95%" = f(pr[2]),
  "Limite superiore al 95%" = f(pr[3]),
  "Fattore di Duan" = f(duan),
  "Estrapolazione" = if (p$x0 > max(d$x) || p$x0 < min(d$x)) "sì" else "no"
)
data <- data.frame(d[, c("x", "y")], cook = round(d$cook, 4), influente = d$influente)
names(data)[1:2] <- c("{{x}}", "{{y}}")

# Dati, retta stimata e banda di previsione nelle unità originali; residui contro valori stimati.
griglia <- data.frame(X = seq(min(d$X), max(d$X), length.out = 200))
banda <- as.data.frame(predict(fit, griglia, interval = "prediction", level = 0.95))
banda$x <- if (logscala) 10^griglia$X else griglia$X
if (logscala) banda[, c("fit", "lwr", "upr")] <- 10^banda[, c("fit", "lwr", "upr")]
d$stato <- ifelse(d$influente, "Influente (Cook > 4/n)", "Regolare")
g1 <- ggplot(d, aes(x = x, y = y)) +
  geom_ribbon(data = banda, aes(x = x, ymin = lwr, ymax = upr), inherit.aes = FALSE,
              fill = col_geo[1], alpha = 0.15) +
  geom_line(data = banda, aes(x = x, y = fit), colour = col_geo[2], linewidth = 1) +
  geom_point(aes(colour = stato), size = 2.4, alpha = 0.85) +
  scale_colour_manual(values = c("Influente (Cook > 4/n)" = col_geo[2], "Regolare" = col_geo[1])) +
  labs(title = "{{titolo1}}", subtitle = paste("Scala", p$scala, "· banda: previsione al 95%"),
       x = "{{xlab}}", y = "{{ylab}}")
if (logscala) g1 <- g1 + scale_x_log10() + scale_y_log10()
usate$stimato <- fitted(fit)
usate$residuo <- residuals(fit)
g2 <- ggplot(usate, aes(x = stimato, y = residuo)) +
  geom_hline(yintercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2.2, alpha = 0.85) +
  labs(title = "Residui del modello", subtitle = if (logscala) "Unità logaritmiche (log10)" else "Unità originali",
       x = "Valore stimato", y = "Residuo")
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M07',
    prerequisites=['M05', 'M07'],
    preparation='Logaritmi in base 10, regressione lineare ai minimi quadrati, residui e intervalli di previsione.',
    formula=r'\begin{gathered}\log_{10} y=\beta_0+\beta_1\log_{10} x+\varepsilon\\ y=10^{\beta_0}\,x^{\beta_1}\,10^{\varepsilon}\end{gathered}',
    formulaExplanation='Una legge di potenza y = a x^b diventa una retta nel piano dei logaritmi: la pendenza β₁ è l’esponente b e l’intercetta β₀ è log₁₀ a. L’errore ε, additivo nei logaritmi, agisce come un fattore nelle unità originali, per cui la dispersione {{ydel}} cresce con il suo livello.',
    controls=[
        dict(key='scala', type='select', label='Scala della regressione', value='logaritmica',
             options=[dict(value='logaritmica', label='Logaritmica in entrambi gli assi'), dict(value='lineare', label='Lineare nelle unità originali')]),
        dict(key='influenti', type='select', label='Osservazioni influenti', value='incluse',
             options=[dict(value='incluse', label='Incluse nella stima'), dict(value='escluse', label='Escluse se la distanza di Cook supera 4/n')]),
        dict(key='xmax', type='number', label='{{xmaxcontrol}}', value=0, min=0, max=0, step=1),
        dict(key='x0', type='number', label='{{x0control}}', value=0, min=0, max=0, step=1),
    ],
    code=CODE,
    limitations=[
        'La distanza di Cook indica quanto una coppia sposta la retta; la sua esclusione richiede una ragione fisica documentata.',
        'L’intervallo di previsione presuppone residui indipendenti, con varianza costante nella scala della regressione.',
    ],
    sources=[
        dict(label='R · documentazione di lm', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html'),
        dict(label='R · distanza di Cook e misure di influenza', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/influence.measures.html'),
        dict(label='Duan 1983 · Smearing estimate, JASA 78', url='https://doi.org/10.2307/2288126'),
    ],
    reading='Nella scala [[p.scala]], con {{xname}} fino a [[p.xmax]] {{xunit}} e le osservazioni influenti [[p.influenti]], la retta usa [[Osservazioni usate]] coppie: la pendenza vale [[Pendenza]] con errore standard [[Errore standard della pendenza]] e R² = [[R quadro]]. Per {{xname}} pari a [[p.x0]] {{xunit}} la previsione è [[{{yprev}}]] {{yunit}}, fra [[Limite inferiore al 95%]] e [[Limite superiore al 95%]] {{yunit}} al 95%; il fattore di Duan vale [[Fattore di Duan]]. La previsione estrapola oltre i dati usati: [[Estrapolazione]].',
    variants=[dict(scala='lineare'), dict(influenti='escluse')],
    guide=dict(
        introduction='Molte relazioni di scala della geologia, fra dimensioni, portate e profondità, seguono leggi di potenza. La soluzione confronta la retta nelle unità originali con quella nel piano dei logaritmi, misura l’influenza delle singole osservazioni e costruisce una previsione con il suo intervallo, distinguendo la mediana dalla media quando si torna dalle unità logaritmiche a quelle originali.',
        hints=[
            'Se y = a x^b, quale relazione lega log₁₀ y e log₁₀ x? Che significato assume la pendenza della retta?',
            'Nel grafico dei residui della scala lineare, la dispersione resta costante al crescere del valore stimato?',
            'La distanza di Cook di un’osservazione dipende dal suo residuo e dalla sua posizione lungo l’asse orizzontale: quali coppie possono spostare di più la retta?',
        ],
        stages=[
            dict(title='Preparare le variabili', blocks=[0],
                 explanation='Il codice copia {{xname}} e {{yname}} in un data frame, verifica che siano positive, conserva le osservazioni fino al massimo scelto {{xdel}} e calcola i logaritmi decimali quando la scala è logaritmica. Il controllo sulla positività precede il logaritmo, che per valori nulli o negativi non è definito.',
                 observe='Con i parametri iniziali entrano nell’analisi [[v0|Osservazioni usate]] coppie.'),
            dict(title='Stimare la retta e misurare l’influenza', blocks=[1],
                 explanation='lm stima la retta ai minimi quadrati. cooks.distance misura, per ogni osservazione, lo spostamento complessivo dei valori stimati quando quella osservazione viene tolta, in unità della varianza dei residui; le coppie oltre 4/n sono segnalate. Quando il controllo le esclude, la retta viene stimata di nuovo senza di esse.',
                 observe='Nel piano dei logaritmi la pendenza vale [[v0|Pendenza]], con errore standard [[v0|Errore standard della pendenza]], e [[v0|Osservazioni influenti]] coppie superano la soglia di Cook.'),
            dict(title='Prevedere e tornare alle unità originali', blocks=[2],
                 explanation='predict con interval = "prediction" fornisce la previsione e l’intervallo al 95% per una nuova osservazione nel valore scelto {{xdel}}. Nella scala logaritmica i tre valori tornano alle unità originali con la potenza di 10: la previsione diventa la mediana condizionata, e il fattore di Duan, media di 10 elevato ai residui, indica di quanto la media supera la mediana.',
                 observe='Per {{x0text}} la previsione è [[v0|{{yprev}}]] {{yunit}}, con intervallo da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]] {{yunit}}; il fattore di Duan vale [[v0|Fattore di Duan]].'),
            dict(title='Rappresentare dati e residui', blocks=[3],
                 explanation='Il primo grafico riporta le coppie, la retta e la banda di previsione nelle unità originali, con assi logaritmici quando la stima avviene nei logaritmi; le osservazioni influenti hanno un colore distinto. Il secondo grafico riporta i residui contro i valori stimati, per controllare linearità e varianza costante.',
                 observe='Nella scala logaritmica i residui formano una nuvola di ampiezza circa costante attorno allo zero; nella scala lineare la loro dispersione cresce con il valore stimato.'),
        ],
        interpretation=[
            'Nella scala lineare la pendenza vale [[v1|Pendenza]] {{slopeunit}} e l’intervallo di previsione per {{x0text}} va da [[v1|Limite inferiore al 95%]] a [[v1|Limite superiore al 95%]] {{yunit}}. Con varianza supposta costante l’intervallo ha la stessa ampiezza per valori piccoli e grandi {{xdel}}, mentre i dati mostrano una dispersione proporzionale al livello: la scala logaritmica descrive questa dispersione con un errore moltiplicativo.',
        ],
        alternatives=[
            'La regressione non lineare di y = a x^b con nls stima i parametri nelle unità originali; con un errore additivo sottovaluta però la dispersione dei valori grandi.',
            'Una regressione robusta, per esempio con lo stimatore di Huber, riduce il peso delle osservazioni anomale senza escluderle.',
        ],
        pitfalls=[
            'Escludere le osservazioni influenti senza una ragione fisica riduce artificialmente la dispersione e restringe l’intervallo di previsione.',
            'Una previsione oltre il massimo osservato {{xdel}} è un’estrapolazione: la legge di potenza può cambiare forma fuori dall’intervallo dei dati.',
            'Usare 10 elevato alla previsione logaritmica come stima della media la sottostima; il fattore di Duan corregge la distorsione quando i residui sono omogenei.',
        ],
    ),
)

WORLDS = {
    'M07-d': dict(
        planet='Cassini d', family='acid', seed=7041,
        title='Altezza e diametro dei piccoli vulcani a scudo di Cassini d',
        question='Gli scudi vulcanici di Cassini d sono geometricamente simili a tutte le scale, oppure gli edifici più larghi sono relativamente più bassi?',
        narrative=[
            'Le nubi acide di Cassini d nascondono la superficie alla luce visibile. Il radar ad apertura sintetica e l’altimetro radar ne ricostruiscono la forma, come fece la sonda Magellan per Venere, le cui pianure sono punteggiate da migliaia di piccoli vulcani a scudo.',
            'Il campione sintetico contiene 60 scudi con diametro fra 1 e 20 km e altezza ricavata dall’altimetria. Nel generatore l’altezza cresce con il diametro elevato a 0,9, per cui gli edifici più larghi hanno in media fianchi un poco meno ripidi.',
            'La regressione nel piano dei logaritmi stima l’esponente e l’altezza attesa di uno scudo largo 15 km. Un esponente pari a 1 indicherebbe edifici geometricamente simili, con lo stesso rapporto fra altezza e diametro a ogni scala.',
        ],
        steps=[
            'Stima l’esponente nel piano dei logaritmi e verifica se l’intervallo di due errori standard comprende 1.',
            'Confronta la previsione per un diametro di 15 km nelle due scale.',
            'Esamina gli scudi segnalati dalla distanza di Cook e la loro posizione nel grafico.',
        ],
        limitations=['Catalogo sintetico: le altezze sono prive degli errori dell’altimetro, che per gli edifici piccoli possono essere confrontabili con l’altezza stessa.'],
        sources=[
            dict(label='NASA NTRS · Piccoli coni vulcanici di Venere per dimensione e quota', url='https://ntrs.nasa.gov/citations/19940016258'),
            dict(label='NASA NTRS · Morfometria e volumi dei grandi vulcani di Venere', url='https://ntrs.nasa.gov/api/citations/19940030925/downloads/19940030925.pdf'),
        ],
        names=dict(xdel='del diametro', xname='il diametro', yname='l’altezza dello scudo', ydel='dell’altezza dello scudo',  x='diametro_km', y='altezza_m', xunit='km', yunit='m',
                   xlab='Diametro alla base [km]', ylab='Altezza [m]', titolo1='Altezza e diametro degli scudi vulcanici',
                   yprev='Altezza prevista [m]', x0text='un diametro di 15 km', slopeunit='m per km',
                   xmaxcontrol='Diametro massimo incluso [km]', x0control='Diametro della previsione [km]'),
        control_values=dict(xmax=dict(value=20, min=5, max=20, step=0.5), x0=dict(value=15, min=1, max=20, step=0.5)),
        observe={'3': 'I residui non mostrano strutture: la loro deviazione standard, 0,11 in log10, resta circa costante lungo tutto l’intervallo dei diametri.'},
        interpretation=[
            'L’esponente stimato vale [[v0|Pendenza]] con errore standard [[v0|Errore standard della pendenza]]: l’intervallo di due errori standard esclude 1, e gli scudi più larghi risultano relativamente più bassi, come nel generatore. Per un diametro di 15 km l’altezza mediana prevista è [[v0|Altezza prevista [m]]] m, con intervallo al 95% da [[v0|Limite inferiore al 95%]] a [[v0|Limite superiore al 95%]] m.',
        ],
        gen=dict(n=60, xmin=1, xmax=20, a=32, b=0.9, sigma=0.12),
        columns=dict(scudo='identificativo dello scudo', diametro_km='diametro alla base, km', altezza_m='altezza sopra la pianura circostante, m'),
        dataset='Catalogo sintetico di 60 piccoli vulcani a scudo con diametro e altezza',
        processing=['Diametro log-uniforme fra 1 e 20 km.', 'Altezza = 32 D^0,9 m per un errore lognormale con deviazione standard 0,12 in log10.'],
        limits=['Forma degli edifici descritta soltanto da diametro e altezza; nessun errore di misura dell’altimetro.'],
    ),
    'M07-b': dict(
        planet='Cassini b', family='barren', seed=7021,
        title='Profondità e diametro dei crateri di Cassini b',
        question='Una sola legge di potenza descrive la profondità di tutti i crateri freschi di Cassini b, dai più piccoli a quelli larghi 60 km?',
        narrative=[
            'La superficie di Cassini b, priva di atmosfera, conserva i crateri da impatto per tempi geologici. Sulla Luna R. J. Pike misurò dalle fotografie delle missioni Apollo la profondità di centinaia di crateri freschi: fino a circa 15 km di diametro i crateri semplici, a forma di scodella, sono profondi circa un quinto del diametro; oltre questa soglia i crateri complessi, con picco centrale e pareti terrazzate, crescono in profondità molto più lentamente.',
            'Il campione sintetico contiene 70 crateri freschi fra 0,5 e 60 km di diametro. Nel generatore la profondità vale 0,196 D^1,01 fino a 15 km, circa un quinto del diametro, e oltre cresce con esponente 0,3.',
            'Una sola retta per tutti i crateri mescola due regimi morfologici. Il controllo sul diametro massimo permette di stimare la relazione dei soli crateri semplici e di confrontarla con quella dell’intero campione.',
        ],
        steps=[
            'Stima la retta con tutti i crateri e osserva i residui dei crateri più grandi.',
            'Limita il diametro a 15 km e confronta l’esponente con 1.',
            'Prevedi la profondità di un cratere di 40 km con le due rette e stabilisci quale previsione è un’estrapolazione.',
        ],
        limitations=['Catalogo sintetico: la transizione fra crateri semplici e complessi è netta a 15 km; nei crateri reali avviene in un intervallo di diametri.'],
        sources=[
            dict(label='Pike 1977 · Profondità e diametro apparenti dei crateri lunari (NASA NTRS)', url='https://ntrs.nasa.gov/citations/19780057837'),
            dict(label='Pike 1980 · Geometric interpretation of lunar craters, USGS PP 1046-C', url='https://pubs.usgs.gov/pp/1046c/report.pdf'),
        ],
        names=dict(xdel='del diametro', xname='il diametro', yname='la profondità', ydel='della profondità',  x='diametro_km', y='profondita_km', xunit='km', yunit='km',
                   xlab='Diametro del bordo [km]', ylab='Profondità [km]', titolo1='Profondità e diametro dei crateri freschi',
                   yprev='Profondità prevista [km]', x0text='un cratere di 40 km', slopeunit='km per km',
                   xmaxcontrol='Diametro massimo incluso [km]', x0control='Diametro della previsione [km]'),
        control_values=dict(xmax=dict(value=60, min=10, max=60, step=1), x0=dict(value=40, min=1, max=60, step=1)),
        variants=[dict(xmax=15)],
        observe={'3': 'I residui disegnano un arco: in media positivi fra 1 e 15 km di diametro, negativi sotto 1 km e soprattutto oltre 30 km, dove valgono in media −0,12 in log10. Una retta unica attraversa la curvatura dovuta al passaggio ai crateri complessi.'},
        interpretation=[
            'Con tutti i crateri l’esponente vale [[v0|Pendenza]] e [[v0|Osservazioni influenti]] crateri superano la soglia di Cook; i residui dei crateri più grandi stanno sistematicamente sotto lo zero. Limitando il diametro a 15 km l’esponente sale a [[v3|Pendenza]], vicino alla proporzionalità dei crateri semplici. La previsione per 40 km con questa retta, [[v3|Profondità prevista [km]]] km, estrapola però la legge dei crateri semplici in un regime in cui non vale, e supera la stima [[v0|Profondità prevista [km]]] km della retta unica; il generatore assegna a un cratere complesso di 40 km circa 4,1 km.',
        ],
        gen=dict(n=70, xmin=0.5, xmax=60, a=0.196, b=1.01, rottura=15, b2=0.3, sigma=0.06),
        columns=dict(cratere='identificativo del cratere', diametro_km='diametro misurato sul bordo, km', profondita_km='profondità dal bordo al fondo, km'),
        dataset='Catalogo sintetico di 70 crateri da impatto freschi con diametro e profondità',
        processing=['Diametro log-uniforme fra 0,5 e 60 km.', 'Profondità = 0,196 D^1,01 km fino a 15 km; oltre, crescita con esponente 0,3 a partire dal valore in 15 km.', 'Errore lognormale con deviazione standard 0,06 in log10.'],
        limits=['Crateri freschi soltanto: nessuna erosione, nessun riempimento e nessuna dipendenza dal tipo di substrato.'],
    ),
    'M07-f': dict(
        planet='Cassini f', family='gaia', seed=7061,
        title='Concentrazione dei sedimenti e portata dei fiumi di Cassini f',
        question='Quale concentrazione di sedimenti in sospensione è attesa in una piena di 400 m³/s, e di quanto la retta dei logaritmi sottostima la media?',
        narrative=[
            'Nei fiumi di Cassini f la concentrazione dei sedimenti in sospensione cresce con la portata: le piene erodono le sponde e rimettono in movimento il materiale depositato sul fondo. La relazione, detta curva di torbidità, si stima con poche misure di concentrazione e si applica poi alla registrazione continua della portata per calcolare il carico trasportato.',
            'Il campione sintetico riporta 55 prelievi con portata fra 2 e 600 m³/s e concentrazione in mg/L. La dispersione attorno alla legge di potenza è ampia, come nei fiumi reali, dove a parità di portata la concentrazione dipende dalla stagione e dalla fase della piena.',
            'R. I. Ferguson mostrò nel 1986 che la regressione ai minimi quadrati sul logaritmo della concentrazione tende a sottostimare il carico, con un difetto che cresce con la dispersione attorno alla curva e può raggiungere il 50%. Il fattore di Duan quantifica la correzione.',
        ],
        steps=[
            'Stima la curva nel piano dei logaritmi e leggi il fattore di Duan.',
            'Confronta l’intervallo di previsione per 400 m³/s nella scala logaritmica e in quella lineare.',
            'Esamina nel grafico dei residui della scala lineare la dispersione alle portate elevate.',
        ],
        limitations=['Catalogo sintetico: nessuna isteresi fra la fase crescente e quella calante delle piene, che nei fiumi reali produce concentrazioni diverse a parità di portata.'],
        sources=[
            dict(label='Ferguson 1986 · River loads underestimated by rating curves', url='https://doi.org/10.1029/wr022i001p00074'),
            dict(label='USGS · Cohn e colleghi 1989, Estimating constituent loads', url='https://pubs.usgs.gov/publication/70016408'),
        ],
        names=dict(xdel='della portata', xname='la portata', yname='la concentrazione dei sedimenti', ydel='della concentrazione dei sedimenti',  x='portata_m3s', y='concentrazione_mgL', xunit='m³/s', yunit='mg/L',
                   xlab='Portata [m³/s]', ylab='Sedimenti in sospensione [mg/L]', titolo1='Curva di torbidità dei fiumi di Cassini f',
                   yprev='Concentrazione prevista [mg/L]', x0text='una portata di 400 m³/s', slopeunit='mg/L per m³/s',
                   xmaxcontrol='Portata massima inclusa [m³/s]', x0control='Portata della previsione [m³/s]'),
        control_values=dict(xmax=dict(value=600, min=50, max=600, step=10), x0=dict(value=400, min=2, max=600, step=1)),
        observe={'3': 'Nel piano dei logaritmi la deviazione standard dei residui vale 0,22 ed è circa costante. Nella scala lineare il residuo medio in valore assoluto passa da 63 mg/L sotto 30 m³/s a 410 mg/L oltre 100 m³/s: la dispersione si apre a ventaglio verso le portate elevate.'},
        interpretation=[
            'L’esponente della curva vale [[v0|Pendenza]] e la previsione mediana per 400 m³/s è [[v0|Concentrazione prevista [mg/L]]] mg/L. Il fattore di Duan, [[v0|Fattore di Duan]], indica che la concentrazione media attesa supera di circa il 14% la mediana: la retta dei logaritmi applicata senza correzione sottostima il carico in sospensione, come osservato da Ferguson.',
        ],
        gen=dict(n=55, xmin=2, xmax=600, a=8, b=0.9, sigma=0.25),
        columns=dict(prelievo='identificativo del prelievo', portata_m3s='portata al momento del prelievo, m³/s', concentrazione_mgL='concentrazione dei sedimenti in sospensione, mg/L'),
        dataset='Campione sintetico di 55 prelievi di sedimenti in sospensione con la portata',
        processing=['Portata log-uniforme fra 2 e 600 m³/s.', 'Concentrazione = 8 Q^0,9 mg/L per un errore lognormale con deviazione standard 0,25 in log10.'],
        limits=['Nessuna isteresi, nessuna stagionalità e nessuna dipendenza dalla durata della piena.'],
    ),
}
