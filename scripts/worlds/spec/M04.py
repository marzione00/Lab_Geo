# M04 · Probabilità: intervalli fra eventi, memoria del processo e probabilità condizionate.
CODE = r"""# Istanti degli eventi in {{tunit}} dall'inizio dell'osservazione e intervalli fra eventi consecutivi.
t <- sort(observations$tempo)
durata <- {{durata}}
x <- diff(t)
stopifnot(length(x) >= 20, all(x > 0))
cv <- sd(x) / mean(x)

# Esponenziale e Weibull stimate per massima verosimiglianza; la Weibull con forma 1 coincide con
# l'esponenziale. L'AIC confronta i due modelli penalizzando il parametro aggiuntivo; la statistica di
# Kolmogorov-Smirnov è la distanza massima fra la ripartizione empirica e quella esponenziale.
lw <- function(par) -sum(dweibull(x, shape = exp(par[1]), scale = exp(par[2]), log = TRUE))
fw <- optim(c(0, log(mean(x))), lw)
k <- exp(fw$par[1])
s <- exp(fw$par[2])
aic_e <- -2 * sum(dexp(x, 1 / mean(x), log = TRUE)) + 2
aic_w <- 2 * fw$value + 4
xs <- sort(x)
Fx <- pexp(xs, 1 / mean(x))
ks <- max(c(seq_along(xs) / length(xs) - Fx, Fx - (seq_along(xs) - 1) / length(xs)))

# Probabilità di almeno un evento nella finestra w, sapendo che dall'ultimo evento è trascorso t0.
# Per l'esponenziale non dipende da t0; per la Weibull sì. La frequenza osservata usa gli intervalli
# più lunghi di t0 e conta quelli terminati entro t0 + w.
w <- p$finestra
t0 <- p$trascorso
p_esp <- 1 - exp(-w / mean(x))
p_wei <- 1 - exp((t0 / s)^k - ((t0 + w) / s)^k)
lunghi <- x[x > t0]
p_oss <- if (length(lunghi) >= 5) mean(lunghi <= t0 + w) else NA_real_
metrics <- metric(
  "Eventi" = length(t),
  "Tasso medio [eventi per {{tsing}}]" = f(length(t) / durata),
  "Intervallo medio [{{tunit}}]" = f(mean(x)),
  "Coefficiente di variazione degli intervalli" = f(cv),
  "Forma della Weibull" = f(k),
  "AIC esponenziale meno AIC Weibull" = f(aic_e - aic_w, 3),
  "Statistica di Kolmogorov-Smirnov" = f(ks),
  "Probabilità con l’esponenziale" = f(p_esp),
  "Probabilità con la Weibull" = f(p_wei),
  "Intervalli più lunghi del tempo trascorso" = length(lunghi),
  "Frequenza osservata" = f(p_oss)
)
data <- data.frame(intervallo = seq_along(x), durata = round(x, 4))

# Istogramma degli intervalli con le due densità e funzione di sopravvivenza in scala logaritmica.
griglia <- data.frame(x = seq(min(x), max(x), length.out = 300))
griglia$esponenziale <- dexp(griglia$x, 1 / mean(x))
griglia$weibull <- dweibull(griglia$x, k, s)
dens <- rbind(data.frame(x = griglia$x, y = griglia$esponenziale, modello = "Esponenziale"),
              data.frame(x = griglia$x, y = griglia$weibull, modello = "Weibull"))
g1 <- ggplot(data.frame(x = x), aes(x = x)) +
  geom_histogram(aes(y = after_stat(density)), bins = 30, fill = col_geo[1], alpha = 0.55) +
  geom_line(data = dens, aes(x = x, y = y, colour = modello), linewidth = 1) +
  scale_colour_manual(values = c(Esponenziale = col_geo[2], Weibull = col_geo[3])) +
  coord_cartesian(ylim = c(0, 1.4 * max(hist(x, breaks = 30, plot = FALSE)$density))) +
  labs(title = "{{titolo1}}", subtitle = paste(length(x), "intervalli; forma della Weibull", round(k, 2)),
       x = "Intervallo fra eventi [{{tunit}}]", y = "Densità")
sopr <- data.frame(x = sort(x), y = 1 - (seq_along(x) - 0.5) / length(x))
curve <- rbind(data.frame(x = griglia$x, y = exp(-griglia$x / mean(x)), modello = "Esponenziale"),
               data.frame(x = griglia$x, y = exp(-(griglia$x / s)^k), modello = "Weibull"))
g2 <- ggplot(sopr, aes(x = x, y = y)) +
  geom_point(colour = col_geo[1], size = 1.6, alpha = 0.7) +
  geom_line(data = curve, aes(colour = modello), linewidth = 1) +
  geom_vline(xintercept = c(t0, t0 + w), linetype = 2, colour = "grey45") +
  scale_y_log10() + scale_colour_manual(values = c(Esponenziale = col_geo[2], Weibull = col_geo[3])) +
  labs(title = "Funzione di sopravvivenza degli intervalli", subtitle = "Tratteggi: tempo trascorso e fine della finestra",
       x = "Intervallo [{{tunit}}]", y = "Quota di intervalli più lunghi")
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M04',
    prerequisites=['M04', 'M05'],
    preparation='Distribuzione esponenziale e processo di Poisson, funzione di ripartizione, verosimiglianza e AIC.',
    formula=r'\begin{gathered}S(t)=e^{-(t/s)^k},\qquad h(t)=\frac{k}{s}\Bigl(\frac{t}{s}\Bigr)^{k-1}\\ P\bigl(T\le t_0+w\mid T>t_0\bigr)=1-\frac{S(t_0+w)}{S(t_0)}\end{gathered}',
    formulaExplanation='S è la funzione di sopravvivenza della Weibull, la probabilità che un intervallo T superi t; h è il tasso istantaneo degli eventi, crescente nel tempo per k > 1, costante per k = 1 come nell’esponenziale, decrescente per k < 1. La probabilità di almeno un evento nella finestra w, dopo un tempo t₀ trascorso senza eventi, è il complemento del rapporto fra le due sopravvivenze.',
    controls=[
        dict(key='finestra', type='number', label='Finestra della previsione [{{tunit}}]', value=0, min=0, max=0, step=1),
        dict(key='trascorso', type='number', label='Tempo trascorso dall’ultimo evento [{{tunit}}]', value=0, min=0, max=0, step=1),
    ],
    code=CODE,
    limitations=['Gli intervalli sono trattati come indipendenti: una dipendenza fra intervalli consecutivi richiede modelli con memoria più lunga di un evento.'],
    sources=[
        dict(label='R · distribuzione di Weibull, dweibull', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/Weibull.html'),
        dict(label='R · ottimizzazione con optim', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/optim.html'),
    ],
    reading='Con [[Eventi]] eventi e un intervallo medio di [[Intervallo medio [{{tunit}}]]] {{tunit}}, il coefficiente di variazione vale [[Coefficiente di variazione degli intervalli]] e la forma della Weibull [[Forma della Weibull]]; la differenza di AIC fra esponenziale e Weibull è [[AIC esponenziale meno AIC Weibull]]. Dopo [[p.trascorso]] {{tunit}} senza eventi, la probabilità di almeno un evento nei successivi [[p.finestra]] {{tunit}} vale [[Probabilità con l’esponenziale]] con l’esponenziale e [[Probabilità con la Weibull]] con la Weibull; fra gli [[Intervalli più lunghi del tempo trascorso]] intervalli più lunghi del tempo trascorso la frequenza osservata è [[Frequenza osservata]].',
    variants=[],
    guide=dict(
        introduction='Un processo di eventi ha memoria quando la probabilità del prossimo evento dipende dal tempo trascorso dall’ultimo. La soluzione calcola gli intervalli fra eventi, stima un’esponenziale, priva di memoria, e una Weibull, che ne ha una, le confronta con l’AIC e con la funzione di sopravvivenza e calcola la probabilità di almeno un evento in una finestra, dato il tempo già trascorso.',
        hints=[
            'Per un processo di Poisson il coefficiente di variazione degli intervalli vale 1. Che cosa indica un valore molto maggiore?',
            'In una funzione di sopravvivenza con asse verticale logaritmico, che forma ha l’esponenziale?',
            'Se il tasso istantaneo decresce dopo ogni evento, una lunga pausa rende il prossimo evento più o meno probabile?',
        ],
        stages=[
            dict(title='Calcolare gli intervalli', blocks=[0],
                 explanation='Il codice ordina gli istanti, calcola gli intervalli fra eventi consecutivi e il loro coefficiente di variazione, rapporto fra deviazione standard e media: vale 1 per un processo di Poisson, meno di 1 per eventi regolari, più di 1 per eventi raggruppati.',
                 observe='Gli eventi sono [[v0|Eventi]], con un intervallo medio di [[v0|Intervallo medio [{{tunit}}]]] {{tunit}} e un coefficiente di variazione di [[v0|Coefficiente di variazione degli intervalli]].'),
            dict(title='Stimare i modelli', blocks=[1],
                 explanation='optim minimizza l’opposto della log-verosimiglianza della Weibull rispetto ai logaritmi di forma e scala, che restano così positive; per l’esponenziale la stima è la media degli intervalli. L’AIC somma all’opposto del doppio della log-verosimiglianza due unità per parametro: una differenza positiva fra AIC esponenziale e AIC Weibull favorisce la Weibull. La statistica di Kolmogorov-Smirnov misura la distanza massima fra la ripartizione empirica e quella esponenziale.',
                 observe='La forma stimata vale [[v0|Forma della Weibull]], la differenza di AIC [[v0|AIC esponenziale meno AIC Weibull]] e la statistica di Kolmogorov-Smirnov [[v0|Statistica di Kolmogorov-Smirnov]].'),
            dict(title='Calcolare la probabilità condizionata', blocks=[2],
                 explanation='Con l’esponenziale la probabilità dipende soltanto dalla finestra w; con la Weibull dipende anche dal tempo t₀ trascorso senza eventi. La frequenza osservata considera gli intervalli più lunghi di t₀ e conta la quota che termina entro t₀ + w; con meno di cinque intervalli disponibili non viene calcolata.',
                 observe='Con t₀ = 0 la probabilità vale [[v0|Probabilità con l’esponenziale]] con l’esponenziale e [[v0|Probabilità con la Weibull]] con la Weibull, contro una frequenza osservata di [[v0|Frequenza osservata]].'),
            dict(title='Rappresentare intervalli e sopravvivenza', blocks=[3],
                 explanation='Il primo grafico confronta l’istogramma degli intervalli con le due densità stimate. Il secondo riporta la funzione di sopravvivenza empirica in scala logaritmica: l’esponenziale vi appare come una retta, e una curva che si appiattisce indica intervalli lunghi più frequenti del previsto. I tratteggi segnano t₀ e t₀ + w.',
                 observe=''),
        ],
        interpretation=[],
        alternatives=[
            'Le distribuzioni gamma e log-logistica descrivono anch’esse intervalli più o meno regolari; l’AIC permette di confrontarle con la Weibull sugli stessi dati.',
            'Quando il tasso cambia nel tempo, un processo di Poisson non omogeneo, con tasso stimato in finestre successive, separa la variazione del tasso dalla memoria del processo.',
        ],
        pitfalls=[
            'La statistica di Kolmogorov-Smirnov calcolata con la media stimata dagli stessi dati risulta più piccola del dovuto: i valori critici della tabella classica non si applicano.',
            'Una forma della Weibull minore di 1 può nascere da un tasso variabile nel tempo, anche quando ogni tratto della serie è un processo di Poisson.',
            'Con tempi trascorsi elevati restano pochi intervalli per la frequenza osservata, e la sua incertezza cresce.',
        ],
    ),
)

WORLDS = {
    'M04-b': dict(
        planet='Aurin b', family='arctic', seed=4042,
        title='I distacchi di iceberg dal fronte di un ghiacciaio di Aurin b',
        question='Dopo 12 ore senza distacchi, è più o meno probabile che un iceberg si stacchi nelle 6 ore successive?',
        narrative=[
            'Ai fronti dei ghiacciai che terminano in mare il ghiaccio si stacca in iceberg di dimensioni molto variabili, a intervalli irregolari. Le osservazioni continue di due ghiacciai delle Svalbard hanno mostrato distribuzioni ampie sia delle dimensioni degli iceberg sia degli intervalli fra distacchi successivi; i geofoni installati vicino al fronte registrano una parte dei distacchi come segnali sismici.',
            'Il catalogo di Aurin b riporta [[v0|Eventi]] distacchi osservati in 30 giorni sul fronte di un ghiacciaio, con l’istante in ore dall’inizio dell’osservazione. Nel generatore gli intervalli seguono una Weibull con forma 0,7: i distacchi tendono a raggrupparsi, e dopo una lunga pausa il fronte resta più spesso tranquillo.',
            'Un processo senza memoria, come quello di Poisson, assegna la stessa probabilità a ogni finestra, qualunque sia il tempo trascorso. L’indagine verifica se i distacchi hanno memoria e quanto questa cambia la probabilità del prossimo evento.',
        ],
        steps=[
            'Leggi il coefficiente di variazione e la forma della Weibull e confrontali con il valore 1 di un processo di Poisson.',
            'Calcola la probabilità di un distacco nelle prossime 6 ore dopo 0, 6 e 12 ore di pausa.',
            'Confronta le probabilità dei modelli con le frequenze osservate.',
        ],
        limitations=['Catalogo sintetico con intervalli indipendenti; le serie reali risentono delle stagioni, con aumenti del tasso di distacco in autunno.'],
        sources=[
            dict(label='Chapuis e Tetzlaff 2014 · Variabilità dei distacchi dei ghiacciai di marea, Journal of Glaciology', url='https://www.cambridge.org/core/product/8628A0AA67DCC689DA950B794C544DAE'),
            dict(label='Köhler e colleghi 2012 · Segnali sismici dei distacchi a Kronebreen, The Cryosphere 6', url='https://tc.copernicus.org/articles/6/393/2012/'),
        ],
        names=dict(tunit='ore', tsing='ora', durata='720', titolo1='Intervalli fra distacchi successivi'),
        control_values=dict(finestra=dict(value=6, min=1, max=24, step=1), trascorso=dict(value=0, min=0, max=24, step=1)),
        variants=[dict(trascorso=6), dict(trascorso=12)],
        observe={'3': 'Nella scala logaritmica la sopravvivenza empirica si allontana dalla retta dell’esponenziale: gli intervalli lunghi sono più frequenti del previsto, e la curva della Weibull li segue.'},
        interpretation=['La forma della Weibull, [[v0|Forma della Weibull]], e il coefficiente di variazione, [[v0|Coefficiente di variazione degli intervalli]], indicano distacchi raggruppati, e l’AIC favorisce la Weibull di [[v0|AIC esponenziale meno AIC Weibull]] unità. Con una forma minore di 1 il tasso istantaneo decresce dopo ogni distacco: la probabilità di un distacco nelle 6 ore successive scende da [[v0|Probabilità con la Weibull]] subito dopo un evento a [[v2|Probabilità con la Weibull]] dopo 12 ore di pausa, in accordo con le frequenze osservate, [[v0|Frequenza osservata]] e [[v2|Frequenza osservata]]. L’esponenziale assegna a entrambe le situazioni la stessa probabilità, [[v0|Probabilità con l’esponenziale]].'],
        gen=dict(processo='weibull', forma=0.7, scala=2.6, durata=720, cifre=3),
        columns=dict(evento='numero progressivo del distacco', tempo='istante del distacco, ore dall’inizio dell’osservazione'),
        dataset='Catalogo sintetico dei distacchi di iceberg in 30 giorni di osservazione continua',
        processing=['Intervalli fra distacchi estratti da una Weibull con forma 0,7 e scala 2,6 ore.', 'Istanti come somme cumulate degli intervalli, troncati a 720 ore.'],
        limits=['Nessuna dipendenza dalla dimensione dei distacchi, dalla marea o dalla stagione.'],
    ),
    'M04-d': dict(
        planet='Aurin d', family='barren', seed=4044,
        title='Gli impatti di meteoroidi sulla superficie di Aurin d',
        question='I lampi d’impatto di Aurin d arrivano come un processo di Poisson, e che cosa significa una forma della Weibull minore di 1?',
        narrative=[
            'Un meteoroide che colpisce una superficie senza atmosfera produce un breve lampo di luce, visibile dalla Terra sulla parte in ombra della Luna. Il programma di monitoraggio del Marshall Space Flight Center della NASA ha registrato oltre 300 lampi dal 2006; fuori dagli sciami meteorici il tasso osservato era di circa 0,2 impatti all’ora, mentre durante gli sciami può raggiungere un lampo all’ora.',
            'Il catalogo di Aurin d riporta [[v0|Eventi]] lampi in 400 ore di osservazione. Nel generatore gli impatti sporadici arrivano con un tasso costante di 0,19 all’ora, e fra la centocinquantesima e la centonovantesima ora uno sciame aggiunge in media un lampo all’ora.',
            'Entro ciascun tratto il processo è senza memoria, ma la serie completa mescola due tassi. L’indagine confronta l’esponenziale e la Weibull e interpreta il risultato alla luce di questa mescolanza.',
        ],
        steps=[
            'Leggi il coefficiente di variazione e la forma della Weibull.',
            'Confronta le probabilità dei due modelli per una finestra di 5 ore dopo 0, 5 e 10 ore senza impatti.',
            'Spiega perché un processo senza memoria a tratti produce una forma minore di 1.',
        ],
        limitations=['Catalogo sintetico con osservazione continua; i lampi reali si osservano soltanto con la Luna in fase adatta e di notte, in finestre interrotte.'],
        sources=[
            dict(label='Suggs e colleghi 2014 · Flusso di meteoroidi dal monitoraggio degli impatti lunari (arXiv)', url='https://web3.arxiv.org/abs/1404.6458'),
            dict(label='NASA NTRS · Il programma di monitoraggio degli impatti lunari, 2007', url='https://ntrs.nasa.gov/api/citations/20070032706/downloads/20070032706.pdf'),
        ],
        names=dict(tunit='ore', tsing='ora', durata='400', titolo1='Intervalli fra lampi d’impatto'),
        control_values=dict(finestra=dict(value=5, min=1, max=20, step=1), trascorso=dict(value=0, min=0, max=15, step=1)),
        variants=[dict(trascorso=5), dict(trascorso=10)],
        observe={'3': 'La sopravvivenza empirica scende rapidamente per gli intervalli brevi, quasi tutti durante lo sciame, e si appiattisce per quelli lunghi del fondo sporadico: la retta dell’esponenziale passa fra i due gruppi.'},
        interpretation=['La forma della Weibull vale [[v0|Forma della Weibull]] e l’AIC la preferisce all’esponenziale di [[v0|AIC esponenziale meno AIC Weibull]] unità, anche se ogni tratto della serie è un processo di Poisson. Gli intervalli brevi dello sciame e quelli lunghi del fondo sporadico formano una mescolanza di esponenziali con tassi diversi, e una mescolanza di questo tipo ha un coefficiente di variazione maggiore di 1, qui [[v0|Coefficiente di variazione degli intervalli]]. La forma minore di 1 descrive il cambiamento del tasso: la probabilità della Weibull, che scende a [[v2|Probabilità con la Weibull]] dopo 10 ore senza impatti, va letta come effetto della mescolanza.'],
        gen=dict(processo='mista', tasso=0.19, tasso2=1.0, da=150, a=190, durata=400, cifre=3),
        columns=dict(evento='numero progressivo del lampo', tempo='istante del lampo, ore dall’inizio dell’osservazione'),
        dataset='Catalogo sintetico dei lampi d’impatto in 400 ore di osservazione, con uno sciame meteorico',
        processing=['Impatti sporadici: processo di Poisson con tasso 0,19 all’ora per 400 ore.', 'Sciame: processo di Poisson aggiuntivo con tasso 1 all’ora fra le ore 150 e 190.'],
        limits=['Nessuna soglia di luminosità e nessuna interruzione dell’osservazione.'],
    ),
    'M04-f': dict(
        planet='Aurin f', family='acid', seed=4046,
        title='Le esplosioni di un cratere sotto le nubi di Aurin f',
        question='Le esplosioni del cratere di Aurin f, che sembrano ripetersi a intervalli regolari, hanno memoria, oppure formano un processo di Poisson?',
        narrative=[
            'Sullo Stromboli l’attività ordinaria consiste in esplosioni brevi e moderate, separate in media da 10 a 20 minuti. All’osservazione diretta le esplosioni sembrano ripetersi con regolarità; l’analisi dei tempi fra i terremoti esplosivi registrati in continuo ha però mostrato una distribuzione compatibile con un processo di Poisson.',
            'Sotto le nubi acide di Aurin f un radiometro a microonde in orbita ha registrato per 48 ore le esplosioni di un cratere, [[v0|Eventi]] in tutto. Nel generatore le esplosioni seguono un processo di Poisson con un intervallo medio di 15 minuti.',
            'A questo livello le scelte spettano allo studente: quale modello adottare, come verificarne l’adeguatezza e quale probabilità comunicare per i prossimi minuti.',
        ],
        steps=[
            'Stima i due modelli e decidi quale adottare sulla base dell’AIC e della forma della Weibull.',
            'Verifica che la probabilità di un’esplosione nei prossimi 10 minuti resti la stessa per tempi trascorsi diversi.',
            'Valuta l’incertezza della frequenza osservata quando il tempo trascorso supera 30 minuti.',
        ],
        limitations=['Catalogo sintetico con osservazione continua; uno strumento reale perderebbe le esplosioni deboli e quelle coperte da nubi più dense.'],
        sources=[
            dict(label='Bevilacqua e colleghi 2020 · Esplosioni maggiori e parossismi dello Stromboli, Scientific Reports', url='https://pmc.ncbi.nlm.nih.gov/articles/PMC7566485'),
            dict(label='Bottiglieri e colleghi 2005 · Intervalli fra terremoti esplosivi dello Stromboli, Europhysics Letters 72', url='https://doi.org/10.1209/epl/i2005-10258-0'),
        ],
        names=dict(tunit='minuti', tsing='minuto', durata='2880', titolo1='Intervalli fra esplosioni successive'),
        control_values=dict(finestra=dict(value=10, min=1, max=60, step=1), trascorso=dict(value=0, min=0, max=45, step=1)),
        variants=[dict(trascorso=10), dict(trascorso=30)],
        observe={'3': 'La sopravvivenza empirica segue la retta dell’esponenziale per quasi tutto l’intervallo, e la curva della Weibull le si sovrappone.'},
        interpretation=['La forma della Weibull, [[v0|Forma della Weibull]], è vicina a 1 e l’AIC preferisce l’esponenziale, che ha un parametro in meno: la differenza vale [[v0|AIC esponenziale meno AIC Weibull]]. La probabilità di un’esplosione nei prossimi 10 minuti resta [[v0|Probabilità con l’esponenziale]] per qualunque tempo trascorso, e le frequenze osservate, [[v0|Frequenza osservata]], [[v1|Frequenza osservata]] e [[v2|Frequenza osservata]] dopo 0, 10 e 30 minuti, oscillano attorno a questo valore entro la variabilità dovuta al numero decrescente di intervalli. La regolarità percepita nasce dalla media stabile del processo.'],
        gen=dict(processo='poisson', tasso=1 / 15, durata=2880, cifre=2),
        columns=dict(evento='numero progressivo dell’esplosione', tempo='istante dell’esplosione, minuti dall’inizio dell’osservazione'),
        dataset='Catalogo sintetico delle esplosioni di un cratere in 48 ore di osservazione continua',
        processing=['Processo di Poisson con tasso di un’esplosione ogni 15 minuti per 2880 minuti.'],
        limits=['Nessuna variazione del tasso e nessuna dipendenza dall’energia delle esplosioni.'],
    ),
}
