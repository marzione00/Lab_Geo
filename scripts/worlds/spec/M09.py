# M09 · Serie temporali: scomposizione STL, retta con un evento documentato, autocorrelazione dei residui.
CODE = r"""# {{serie}}: {{frequenza}} valori per anno a intervalli regolari, con il tempo in anni decimali.
# L'analisi inizia dall'anno scelto e prosegue fino all'ultima osservazione.
d <- data.frame(data = observations$data, t = observations$anno_decimale, y = observations$valore)
stopifnot(!anyNA(d$y), all(diff(d$t) > 0))
d <- d[d$t >= p$anno_iniziale - 1e-6, ]
serie <- ts(d$y, start = c(floor(d$t[1]), round((d$t[1] %% 1) * {{frequenza}}) + 1), frequency = {{frequenza}})

# Scomposizione STL: la stagione periodica ripete lo stesso ciclo in ogni anno, quella variabile
# (finestra di 7 anni) può cambiare forma e ampiezza da un anno all'altro.
scomp <- stl(serie, s.window = if (p$stagione == "periodica") "periodic" else 7)
comp <- as.data.frame(scomp$time.series)
d$destag <- d$y - comp$seasonal

# Retta della serie destagionalizzata; con il controllo attivo si aggiunge il termine dell'evento
# documentato, {{evento_desc}}, purché l'evento cada almeno un anno dentro il periodo analizzato.
d$evento <- {{termine}}
stima_evento <- p$evento == "incluso" && {{evento_t}} > min(d$t) + 1 && {{evento_t}} < max(d$t) - 1
modello <- if (stima_evento) lm(destag ~ t + evento, data = d) else lm(destag ~ t, data = d)
s <- summary(modello)$coefficients
d$stima <- fitted(modello)
res <- residuals(modello)

# Autocorrelazione dei residui al ritardo 1 e numerosità efficace n (1 - r1) / (1 + r1): con residui
# dipendenti l'errore standard della pendenza cresce e i gradi di libertà diminuiscono. Il minimo k + 2
# lascia almeno due gradi di libertà al quantile di Student.
r1 <- acf(res, lag.max = 1, plot = FALSE)$acf[2]
n <- nrow(d)
k <- length(coef(modello))
n_eff <- if (p$correzione == "ar1") max(n * (1 - max(r1, 0)) / (1 + max(r1, 0)), k + 2) else n
se <- s["t", 2] * sqrt((n - k) / (n_eff - k))
q <- qt(0.975, n_eff - k)
ampiezza <- function(x) diff(range(x)) / 2
metrics <- metric(
  "Osservazioni" = n,
  "Pendenza [{{unita}}/anno]" = f(s["t", 1]),
  "Errore standard della pendenza" = f(se, 2),
  "Limite inferiore al 95%" = f(s["t", 1] - q * se),
  "Limite superiore al 95%" = f(s["t", 1] + q * se),
  "{{evento_nome}}" = if (stima_evento) f(s["evento", 1]) else "non stimato",
  "Autocorrelazione dei residui al ritardo 1" = f(r1, 2),
  "Numerosità efficace" = round(n_eff),
  "Ampiezza stagionale del primo anno [{{unita}}]" = f(ampiezza(comp$seasonal[1:{{frequenza}}])),
  "Ampiezza stagionale dell’ultimo anno [{{unita}}]" = f(ampiezza(tail(comp$seasonal, {{frequenza}})))
)
data <- data.frame(data = d$data, t = d$t, valore = d$y, trend = round(comp$trend, 3),
                   stagione = round(comp$seasonal, 3), destagionalizzata = round(d$destag, 3),
                   residuo = round(res, 3))

# Serie con il trend STL e la retta stimata; componenti della scomposizione; autocorrelazione dei
# residui della retta fino a due anni di ritardo.
g1 <- ggplot(d, aes(t)) +
  geom_line(aes(y = y, colour = "Osservazioni"), linewidth = 0.4, alpha = 0.7) +
  geom_line(aes(y = comp$trend, colour = "Trend STL"), linewidth = 1) +
  geom_line(aes(y = stima, colour = "Retta stimata"), linewidth = 1, linetype = "22") +
  geom_vline(xintercept = {{evento_t}}, colour = "grey40", linetype = "dotted") +
  annotate("label", x = {{evento_t}}, y = max(d$y), label = "{{evento_etichetta}}", size = 3.8,
           label.size = 0, fill = "#F5F6F3", hjust = 0.5, vjust = 1) +
  coord_cartesian(xlim = range(d$t)) +
  scale_colour_manual(values = c("Osservazioni" = "grey55", "Trend STL" = col_geo[1],
                                 "Retta stimata" = col_geo[2])) +
  labs(title = "{{titolo1}}",
       subtitle = paste("Dal", p$anno_iniziale, "· stagione", p$stagione, "· evento",
                        if (stima_evento) "stimato" else "non stimato"),
       x = "Anno", y = "{{ylab}}")
lunga <- data.frame(t = rep(d$t, 3), valore = c(comp$trend, comp$seasonal, comp$remainder),
                    componente = factor(rep(c("Trend", "Stagione", "Resto"), each = n),
                                        levels = c("Trend", "Stagione", "Resto")))
g2 <- ggplot(lunga, aes(t, valore)) + geom_line(colour = col_geo[1], linewidth = 0.5) +
  facet_wrap(~componente, ncol = 1, scales = "free_y") +
  labs(title = "Componenti della scomposizione STL", subtitle = paste("Stagione", p$stagione),
       x = "Anno", y = "{{unita}}")
a <- acf(res, lag.max = 2 * {{frequenza}}, plot = FALSE)
ac <- data.frame(lag = as.vector(a$lag)[-1], r = as.vector(a$acf)[-1])
g3 <- ggplot(ac, aes(lag, r)) + geom_hline(yintercept = 0, colour = "grey50") +
  geom_hline(yintercept = c(-1, 1) * 1.96 / sqrt(n), colour = col_geo[2], linetype = "dashed") +
  geom_segment(aes(xend = lag, yend = 0), colour = col_geo[1], linewidth = 0.8) +
  labs(title = "Autocorrelazione dei residui della retta", subtitle = "Linee tratteggiate: ±1,96/√n",
       x = "Ritardo [{{passo}}]", y = "Autocorrelazione")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M09',
    prerequisites=['M07', 'M09'],
    preparation='Serie temporali e frequenza, regressione lineare, funzione di autocorrelazione, errore standard di un coefficiente.',
    formula=r'\begin{gathered}y_t-\hat s_t=\beta_0+\beta_1 t+\delta\,e_t+\varepsilon_t\\ n_{\mathrm{eff}}=n\,\dfrac{1-r_1}{1+r_1},\qquad \mathrm{SE}^{*}=\mathrm{SE}\,\sqrt{\dfrac{n-k}{n_{\mathrm{eff}}-k}}\end{gathered}',
    formulaExplanation='La serie, privata della stagione ŝ_t stimata dalla scomposizione STL, viene descritta da una retta nel tempo con un termine e_t per l’evento documentato. Se i residui hanno autocorrelazione r₁ al ritardo 1, le n osservazioni portano l’informazione di circa n_eff valori indipendenti: n_eff sostituisce n nella varianza dei residui, l’errore standard della pendenza cresce del fattore indicato e i gradi di libertà diventano n_eff − k, con k coefficienti stimati.',
    controls=[
        dict(key='stagione', type='select', label='Stagione nella scomposizione STL', value='periodica',
             options=[dict(value='periodica', label='Periodica: lo stesso ciclo in ogni anno'),
                      dict(value='variabile', label='Variabile: finestra di 7 anni')]),
        dict(key='evento', type='select', label='Evento documentato', value='escluso',
             options=[dict(value='escluso', label='Escluso dal modello'), dict(value='incluso', label='{{evento_label}}')]),
        dict(key='correzione', type='select', label='Errore standard della pendenza', value='nessuna',
             options=[dict(value='nessuna', label='Residui supposti indipendenti'),
                      dict(value='ar1', label='Correzione per l’autocorrelazione al ritardo 1')]),
        dict(key='anno_iniziale', type='number', label='Primo anno analizzato', value=0, min=0, max=0, step=1),
    ],
    code=CODE,
    limitations=[
        'La correzione basata sul solo ritardo 1 presuppone residui AR(1); con una memoria più lunga la numerosità efficace va stimata dall’intera funzione di autocorrelazione o da un modello dei residui.',
        'Un evento entra nel modello quando una fonte indipendente lo documenta; cercarlo nei dati e stimarlo poi con gli stessi dati rende ottimistica l’incertezza.',
    ],
    sources=[
        dict(label='R · documentazione di stl', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/stl.html'),
        dict(label='R · documentazione di acf', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/acf.html'),
        dict(label='Santer e colleghi 2000 · Significatività delle tendenze, JGR 105', url='https://doi.org/10.1029/1999JD901105'),
    ],
    reading='Dal [[p.anno_iniziale]] la serie conta [[Osservazioni]] valori. Con la stagione [[p.stagione]] e l’evento [[p.evento]] la pendenza vale [[Pendenza [{{unita}}/anno]]] {{unita}}/anno, con errore standard [[Errore standard della pendenza]] e intervallo al 95% da [[Limite inferiore al 95%]] a [[Limite superiore al 95%]]; {{evento_lettura}}: [[{{evento_nome}}]]. I residui hanno autocorrelazione [[Autocorrelazione dei residui al ritardo 1]] al ritardo 1, e la numerosità usata per l’incertezza è [[Numerosità efficace]].',
    variants=[dict(correzione='ar1')],
    guide=dict(
        introduction='Una serie temporale misurata a intervalli regolari mescola una tendenza, un ciclo stagionale ed eventi puntuali, come il cambio di uno strumento. La soluzione separa la stagione con la scomposizione STL, stima la tendenza con una retta che può includere l’evento documentato e valuta l’incertezza della pendenza tenendo conto dell’autocorrelazione dei residui.',
        hints=[
            'Se due osservazioni consecutive sono fortemente correlate, la seconda porta tanta informazione nuova quanta una osservazione indipendente?',
            'Un gradino verso il basso a metà della serie, assente dal modello, in quale direzione sposta la pendenza della retta?',
            'Che cosa resta nel resto della scomposizione quando l’ampiezza del ciclo cresce ma la stagione è supposta periodica?',
        ],
        stages=[
            dict(title='Preparare la serie temporale', blocks=[0],
                 explanation='Il codice copia tempi e valori, verifica che i tempi crescano e che non manchino valori, conserva le osservazioni a partire dall’anno scelto e costruisce con ts una serie con {{frequenza}} valori per anno. La frequenza dichiarata definisce il ciclo che STL cercherà.',
                 observe='Con i parametri iniziali la serie conta [[v0|Osservazioni]] valori.'),
            dict(title='Separare trend e stagione con STL', blocks=[1],
                 explanation='stl stima la stagione con una regressione locale sulle sottoserie dello stesso periodo dell’anno e il trend con una regressione locale sulla serie destagionalizzata, alternando i due passi. Con s.window = "periodic" la stagione è la stessa in ogni anno; con s.window = 7 ogni sottoserie viene lisciata su una finestra di 7 anni, e il ciclo può cambiare. Sottraendo la stagione si ottiene la serie destagionalizzata.',
                 observe='Con la stagione periodica l’ampiezza del ciclo vale [[v0|Ampiezza stagionale del primo anno [{{unita}}]]] {{unita}} in ogni anno.'),
            dict(title='Stimare la pendenza e l’evento', blocks=[2],
                 explanation='lm stima la retta della serie destagionalizzata sul tempo in anni. Quando l’evento è incluso e cade almeno un anno dentro il periodo analizzato, la colonna evento aggiunge {{evento_desc}}; il suo coefficiente misura l’effetto dell’evento.',
                 observe='Senza l’evento la pendenza vale [[v0|Pendenza [{{unita}}/anno]]] {{unita}}/anno.'),
            dict(title='Valutare l’incertezza con l’autocorrelazione', blocks=[3],
                 explanation='acf calcola l’autocorrelazione dei residui; r1 è il valore al ritardo 1. Con la correzione, la numerosità efficace n (1 − r1)/(1 + r1) sostituisce n: l’errore standard della pendenza cresce e il quantile di Student usa n_eff − k gradi di libertà, con un minimo di due. Le ampiezze stagionali del primo e dell’ultimo anno riassumono come cambia il ciclo.',
                 observe='I residui hanno autocorrelazione [[v0|Autocorrelazione dei residui al ritardo 1]] al ritardo 1; con la correzione la numerosità efficace scende a [[v1|Numerosità efficace]].'),
            dict(title='Rappresentare serie, componenti e autocorrelazione', blocks=[4],
                 explanation='Il primo grafico riporta la serie con il trend STL e la retta stimata, e segna la data dell’evento. Il secondo mostra le tre componenti della scomposizione su scale verticali proprie. Il terzo riporta l’autocorrelazione dei residui della retta fino a due anni di ritardo, con le bande ±1,96/√n attese per residui indipendenti.',
                 observe='Il trend STL segue le variazioni lente che la retta non descrive; l’autocorrelazione dei residui decresce lentamente con il ritardo.'),
        ],
        interpretation=[
            'Con residui supposti indipendenti l’errore standard della pendenza vale [[v0|Errore standard della pendenza]] {{unita}}/anno. La correzione lo porta a [[v1|Errore standard della pendenza]], perché le [[v0|Osservazioni]] osservazioni equivalgono a circa [[v1|Numerosità efficace]] valori indipendenti.',
        ],
        alternatives=[
            'Una regressione con errori ARIMA, con arima e l’argomento xreg, stima insieme la retta, l’evento e la struttura dei residui.',
            'Il test di Mann-Kendall con la pendenza di Sen descrive una tendenza monotona senza supporla lineare; con dati autocorrelati richiede anch’esso una correzione.',
            'Per le serie geodetiche si usano modelli di rumore a legge di potenza stimati per massima verosimiglianza, che descrivono la memoria lunga del rumore flicker.',
        ],
        pitfalls=[
            'Stimare la retta sulla serie con la stagione inclusa, su un numero di anni non intero, distorce la pendenza.',
            'Trattare come indipendenti valori settimanali o mensili autocorrelati produce intervalli troppo stretti.',
            'Una stagione periodica applicata a un ciclo di ampiezza variabile lascia nel resto una parte del ciclo, che aumenta l’autocorrelazione dei residui.',
        ],
    ),
)

WORLDS = {
    'M09-d': dict(
        planet='Nivalis d', family='rocky', seed=9041,
        title='Il sollevamento dell’altopiano di Nivalis d misurato da una stazione GNSS',
        question='Di quanti millimetri all’anno si solleva l’altopiano di Nivalis d, e con quale incertezza, se a metà della serie la stazione ha cambiato antenna?',
        narrative=[
            'Sull’altopiano centrale di Nivalis d una stazione GNSS registra la quota del suolo. Sulla Terra le reti GNSS misurano sollevamenti di pochi millimetri all’anno: secondo la sintesi di P. Sternai e colleghi, nelle Alpi nord-occidentali e centrali il sollevamento raggiunge fra 2 e 2,5 mm all’anno.',
            'La serie sintetica riporta la quota media di 52 intervalli per anno dal 2014 al 2025. Nel generatore il suolo si solleva di 1,8 mm all’anno, un ciclo annuale di 3,5 mm di ampiezza segue le variazioni stagionali di temperatura e di carico, e il rumore unisce una parte bianca a una parte AR(1) con coefficiente 0,75 da una settimana alla successiva. Il registro della stazione documenta la sostituzione dell’antenna alla fine di maggio 2019, che abbassa di 7 mm la quota misurata.',
            'D. Dong e colleghi attribuirono circa il 40% della potenza delle variazioni verticali annuali delle stazioni GPS alla ridistribuzione stagionale delle masse superficiali, e discussero fra gli altri contributi l’espansione termica della roccia. J. Gazeaux e colleghi, con l’esperimento DOGEx, mostrarono che gli offset non corretti distorcono le velocità e somigliano a una passeggiata aleatoria.',
        ],
        steps=[
            'Stima la pendenza senza e con il termine del salto e confronta l’autocorrelazione dei residui.',
            'Applica la correzione per l’autocorrelazione e confronta l’intervallo al 95% con quello ottenuto supponendo residui indipendenti.',
            'Analizza soltanto gli anni successivi al cambio d’antenna e confronta l’errore standard.',
        ],
        limitations=['Serie sintetica: il rumore delle serie GNSS reali è descritto meglio da una combinazione di rumore bianco e rumore flicker, la cui memoria decade più lentamente di quella di un processo AR(1).'],
        sources=[
            dict(label='Sternai e colleghi 2019 · Il sollevamento attuale delle Alpi', url='https://boa.unimib.it/bitstream/10281/229017/2/Sternai%20et%20al.%2c%202019.pdf'),
            dict(label='Dong e colleghi 2002 · Variazioni stagionali apparenti nelle posizioni GPS', url='https://doi.org/10.1029/2001JB000573'),
            dict(label='Gazeaux e colleghi 2013 · Detecting offsets in GPS time series', url='https://doi.org/10.1002/jgrb.50152'),
            dict(label='Mao, Harrison e Dixon 1999 · Noise in GPS coordinate time series', url='https://doi.org/10.1029/1998JB900033'),
        ],
        names=dict(serie='Quota della stazione GNSS', frequenza='52', unita='mm',
                   evento_desc='un gradino di livello dalla sostituzione dell’antenna, a fine maggio 2019',
                   termine='as.numeric(d$t >= 2019.4)', evento_nome='Salto del 2019 [mm]', evento_t='2019.4',
                   evento_etichetta='Nuova antenna', titolo1='Quota della stazione GNSS', ylab='Quota relativa [mm]',
                   passo='settimane', evento_label='Salto per il cambio d’antenna del 2019',
                   evento_lettura='salto del 2019 in millimetri'),
        control_values=dict(anno_iniziale=dict(value=2014, min=2014, max=2020, step=1)),
        variants=[dict(evento='incluso'), dict(evento='incluso', correzione='ar1'), dict(anno_iniziale=2020, correzione='ar1')],
        observe={'4': 'La serie scende di alcuni millimetri a fine maggio 2019 e il trend STL disegna un avvallamento attorno al cambio d’antenna. Senza il salto nel modello l’autocorrelazione dei residui resta sopra le bande per decine di settimane.'},
        interpretation=[
            'Senza il termine dell’antenna la pendenza vale [[v0|Pendenza [mm/anno]]] mm/anno: il gradino verso il basso, a metà della serie, trascina la retta e riduce a circa metà il sollevamento apparente. Con il salto nel modello la pendenza sale a [[v2|Pendenza [mm/anno]]] mm/anno e il salto stimato vale [[v2|Salto del 2019 [mm]]] mm; l’autocorrelazione dei residui scende da [[v0|Autocorrelazione dei residui al ritardo 1]] a [[v2|Autocorrelazione dei residui al ritardo 1]], perché una parte della memoria apparente era il gradino non modellato.',
            'Con il salto e la correzione l’intervallo al 95% va da [[v3|Limite inferiore al 95%]] a [[v3|Limite superiore al 95%]] mm/anno e comprende il valore 1,8 del generatore. Analizzando soltanto gli anni dal 2020 la pendenza vale [[v4|Pendenza [mm/anno]]] mm/anno con errore standard [[v4|Errore standard della pendenza]]: la serie più breve evita l’evento a prezzo di un’incertezza maggiore. Mao e colleghi stimarono che un modello di solo rumore bianco può sottostimare l’errore della velocità GPS di un fattore fra 5 e 11; la correzione AR(1) coglie una parte di questo effetto.',
        ],
        gen=dict(frequenza=52, anni=12, inizio=2014, livello=0, pendenza=1.8, evento='salto', evento_t=2019.4, evento_d=-7,
                 A1=3.5, crescita=0, fase=0.55, A2=0.5, phi=0.75, sd_ar=1.2, sd_bianco=1.5, cifre=1),
        columns=dict(data='data centrale dell’intervallo settimanale', anno_decimale='tempo in anni decimali, 52 intervalli per anno',
                     valore='quota della stazione rispetto al primo valore atteso, mm'),
        dataset='Serie sintetica di 624 quote settimanali di una stazione GNSS, 2014-2025',
        processing=['Quota = 1,8 mm/anno per il tempo, più un ciclo annuale di ampiezza 3,5 mm con massimo a metà estate e un’armonica semestrale di 0,5 mm.',
                    'Gradino di −7 mm dal tempo 2019,4, corrispondente alla sostituzione dell’antenna.',
                    'Rumore AR(1) con coefficiente 0,75 e innovazioni di deviazione standard 1,2 mm, più rumore bianco di 1,5 mm.'],
        limits=['Nessun rumore flicker, nessun dato mancante e nessun carico non stagionale.'],
    ),
    'M09-b': dict(
        planet='Nivalis b', family='desert', seed=9021,
        title='L’abbassamento della falda nelle oasi di Nivalis b',
        question='Di quanto si abbassa ogni anno la falda delle oasi di Nivalis b, e quanto è cambiata la velocità dopo l’apertura del nuovo campo pozzi del 2012?',
        narrative=[
            'Le oasi di Nivalis b dipendono da un acquifero in arenaria ricaricato in un clima più umido del passato. Sulla Terra l’acquifero delle arenarie nubiane, sotto il Sahara orientale, ha caratteristiche simili: secondo il modello di W. Gossel e colleghi le sue acque si infiltrarono durante i periodi umidi di circa 20 000 e 5000 anni fa, e il sistema non ha più raggiunto l’equilibrio.',
            'Un pozzo di osservazione registra ogni mese dal 2000 la profondità della falda sotto il piano campagna. Nel generatore la profondità cresce di 0,35 m all’anno fino al gennaio 2012, quando entra in funzione un nuovo campo pozzi, e di altri 0,9 m all’anno dopo quella data; l’abbassamento estivo dovuto ai prelievi irrigui si amplia con gli anni, e le anomalie si smorzano lentamente, con coefficiente 0,85 da un mese al successivo.',
            'Una serie con forte memoria contiene meno informazione indipendente del numero dei suoi valori. B. D. Santer e colleghi usarono la numerosità efficace basata sull’autocorrelazione al ritardo 1 per valutare la significatività delle tendenze nelle temperature atmosferiche; la stessa correzione si applica alla velocità di abbassamento di una falda.',
        ],
        steps=[
            'Stima una retta unica e poi il modello con la variazione di pendenza del 2012.',
            'Confronta la stagione periodica e quella variabile, e osserva il resto della scomposizione.',
            'Calcola la numerosità efficace e discuti quanta informazione indipendente contiene la serie.',
        ],
        limitations=['Serie sintetica: il pozzo è isolato, mentre una falda reale risponde ai prelievi dei pozzi vicini con ritardi che dipendono dalla distanza e dalla trasmissività dell’acquifero.'],
        sources=[
            dict(label='Gossel, Ebraheem e Wycisk 2004 · Modello di flusso dell’acquifero delle arenarie nubiane', url='https://doi.org/10.1007/s10040-004-0379-4'),
            dict(label='Ebraheem e colleghi 2002 · Prelievi dall’acquifero nubiano non rialimentato', url='https://doi.org/10.1007/s00254-002-0643-7'),
        ],
        names=dict(serie='Profondità della falda nel pozzo di osservazione', frequenza='12', unita='m',
                   evento_desc='una variazione di pendenza dall’apertura del nuovo campo pozzi, nel gennaio 2012',
                   termine='pmax(d$t - 2012, 0)', evento_nome='Variazione della pendenza dal 2012 [m/anno]', evento_t='2012',
                   evento_etichetta='Nuovo campo pozzi', titolo1='Profondità della falda', ylab='Profondità dal piano campagna [m]',
                   passo='mesi', evento_label='Variazione di pendenza dal 2012',
                   evento_lettura='variazione della pendenza dal 2012 in m/anno'),
        control_values=dict(anno_iniziale=dict(value=2000, min=2000, max=2016, step=1)),
        variants=[dict(evento='incluso', correzione='ar1'), dict(stagione='variabile'), dict(anno_iniziale=2012, correzione='ar1')],
        observe={'4': 'Dopo il 2012 la serie scende più rapidamente e la retta unica passa sopra i valori centrali e sotto quelli dei due estremi. Con la stagione periodica il resto della scomposizione conserva un’oscillazione annuale, ampia all’inizio e alla fine della serie.'},
        interpretation=[
            'Una sola retta dal 2000 assegna alla falda un abbassamento di [[v0|Pendenza [m/anno]]] m/anno, valore intermedio fra due regimi. Con la variazione di pendenza nel modello la profondità cresce di [[v2|Pendenza [m/anno]]] m/anno prima del 2012 e di altri [[v2|Variazione della pendenza dal 2012 [m/anno]]] m/anno dopo. Anche con la correzione la numerosità efficace resta di [[v2|Numerosità efficace]] valori su [[v0|Osservazioni]]: il livello della falda conserva a lungo la memoria delle proprie anomalie.',
            'La stagione periodica attribuisce a ogni anno la stessa ampiezza, [[v0|Ampiezza stagionale del primo anno [m]]] m; con la stagione variabile l’ampiezza passa da [[v3|Ampiezza stagionale del primo anno [m]]] m nel 2000 a [[v3|Ampiezza stagionale dell’ultimo anno [m]]] m nell’ultimo anno. Dal 2012 la pendenza vale [[v4|Pendenza [m/anno]]] m/anno, con intervallo al 95% da [[v4|Limite inferiore al 95%]] a [[v4|Limite superiore al 95%]] m/anno.',
        ],
        gen=dict(frequenza=12, anni=24, inizio=2000, livello=35, pendenza=0.35, evento='pendenza', evento_t=2012, evento_d=0.9,
                 A1=0.6, crescita=3, fase=0.54, A2=0.15, phi=0.85, sd_ar=0.12, sd_bianco=0.05, cifre=2),
        columns=dict(data='giorno centrale del mese', anno_decimale='tempo in anni decimali, 12 intervalli per anno',
                     valore='profondità della falda sotto il piano campagna, m'),
        dataset='Serie sintetica di 288 profondità mensili della falda in un pozzo di osservazione, 2000-2023',
        processing=['Profondità = 35 m + 0,35 m/anno per il tempo, più 0,9 m/anno per il tempo trascorso dal 2012.',
                    'Ciclo annuale con massimo a metà estate e ampiezza crescente da 0,6 m nel 2000 a 2,4 m alla fine del periodo, più un’armonica semestrale di 0,15 m.',
                    'Rumore AR(1) con coefficiente 0,85 e innovazioni di deviazione standard 0,12 m, più rumore bianco di 0,05 m.'],
        limits=['Nessun dato mancante, nessuna interferenza fra pozzi e nessuna ricarica.'],
    ),
}
