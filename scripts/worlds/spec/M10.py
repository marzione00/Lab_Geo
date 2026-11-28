# M10 · Previsione: sei metodi stimati sul passato e verificati sugli ultimi mesi tenuti da parte.
CODE = r"""# {{serie}}: valori mensili. Le ultime p$orizzonte osservazioni restano da parte come verifica e
# nessun metodo le vede durante la stima.
y <- observations$valore
stopifnot(!anyNA(y), p$trasformazione == "nessuna" || all(y > 0))
h <- p$orizzonte
n <- length(y) - h
tr <- ts(y[1:n], start = c(observations$anno[1], observations$mese[1]), frequency = 12)
verifica <- y[(n + 1):(n + h)]
z <- if (p$trasformazione == "log") log(tr) else tr
torna <- if (p$trasformazione == "log") exp else identity

# Ogni metodo restituisce la previsione centrale e la sua deviazione standard per i passi 1, ..., h,
# nella scala della stima. I quattro riferimenti usano le formule della varianza degli errori dei
# metodi semplici; Holt-Winters e ARIMA ricavano le bande dal modello stimato.
passi <- seq_len(h)
mese <- cycle(z)
prevedi <- function(metodo) {
  T <- length(z)
  switch(metodo,
    climatologia = { media <- tapply(z, mese, mean); r <- z - media[mese]
      list(f = media[(n + passi - 1) %% 12 + 1], s = rep(sd(r) * sqrt(1 + 12 / T), h)) },
    ultimo = list(f = rep(z[T], h), s = sd(diff(z)) * sqrt(passi)),
    stagionale = list(f = z[T - 12 + (passi - 1) %% 12 + 1],
                      s = sd(diff(z, lag = 12)) * sqrt((passi - 1) %/% 12 + 1)),
    deriva = { b <- (z[T] - z[1]) / (T - 1)
      list(f = z[T] + b * passi, s = sd(diff(z) - b) * sqrt(passi * (1 + passi / (T - 1)))) },
    holtwinters = { pr <- predict(HoltWinters(z), h, prediction.interval = TRUE, level = 0.95)
      list(f = as.numeric(pr[, "fit"]), s = as.numeric(pr[, "upr"] - pr[, "fit"]) / qnorm(0.975)) },
    arima = { tendenza <- {{tendenza}}
      fit <- arima(z, order = c({{ordine}}), seasonal = list(order = c({{stagionale}}), period = 12),
                   xreg = if (tendenza) seq_len(T))
      pr <- predict(fit, h, newxreg = if (tendenza) T + passi)
      list(f = as.numeric(pr$pred), s = as.numeric(pr$se)) })
}

# Errori sull'insieme di verifica, nella scala originale: il metodo scelto in dettaglio, tutti i metodi
# per il confronto. Con i logaritmi la previsione riportata è la mediana, exp della previsione centrale.
metodi <- c("climatologia", "ultimo", "stagionale", "deriva", "holtwinters", "arima")
tutti <- lapply(setNames(metodi, metodi), prevedi)
mae <- sapply(tutti, function(m) mean(abs(torna(m$f) - verifica)))
scelto <- tutti[[p$metodo]]
prev <- torna(scelto$f)
basso <- torna(scelto$f - qnorm(0.975) * scelto$s)
alto <- torna(scelto$f + qnorm(0.975) * scelto$s)
errore <- prev - verifica
metrics <- metric(
  "Mesi di stima" = n,
  "MAE [{{unita}}]" = f(mae[[p$metodo]]),
  "RMSE [{{unita}}]" = f(sqrt(mean(errore^2))),
  "MAE dei primi 3 mesi [{{unita}}]" = f(mean(abs(errore[1:3]))),
  "Rapporto con il MAE {{rif_del}}" = f(mae[[p$metodo]] / mae[["{{rif}}"]]),
  "Copertura dell’intervallo al 95% [%]" = f(100 * mean(verifica >= basso & verifica <= alto)),
  "Previsione centrale più bassa [{{unita}}]" = f(min(prev)),
  "Limite inferiore più basso [{{unita}}]" = f(min(basso)),
  "Metodo con il MAE minimo" = names(which.min(mae))
)
data <- data.frame(anno = observations$anno[(n + 1):(n + h)], mese = observations$mese[(n + 1):(n + h)],
                   osservato = verifica, previsto = signif(prev, 4), basso = signif(basso, 4),
                   alto = signif(alto, 4))

# Ultimi anni della serie con la previsione e l'intervallo al 95%; MAE di tutti i metodi; errore
# assoluto per passo di previsione del metodo scelto e del riferimento.
tempo <- observations$anno + (observations$mese - 0.5) / 12
vista <- max(1, n - 72):(n + h)
storia <- data.frame(t = tempo[vista], y = y[vista])
fut <- data.frame(t = tempo[(n + 1):(n + h)], prev = prev, basso = basso, alto = alto)
g1 <- ggplot() +
  geom_ribbon(data = fut, aes(t, ymin = basso, ymax = alto), fill = col_geo[2], alpha = 0.18) +
  geom_line(data = storia, aes(t, y), colour = "grey35", linewidth = 0.6) +
  geom_line(data = fut, aes(t, prev), colour = col_geo[2], linewidth = 1) +
  geom_vline(xintercept = tempo[n] + 1 / 24, linetype = "dashed", colour = "grey45") +
  labs(title = "{{titolo1}}",
       subtitle = paste("Metodo:", p$metodo, "· banda al 95% · trasformazione:", p$trasformazione),
       x = "Anno", y = "{{ylab}}")
confronto <- data.frame(metodo = factor(metodi, levels = metodi[order(mae)]), mae = mae,
                        scelto = ifelse(metodi == p$metodo, "Metodo scelto", "Altri metodi"))
g2 <- ggplot(confronto, aes(mae, metodo, fill = scelto)) + geom_col(width = 0.65) +
  scale_fill_manual(values = c("Metodo scelto" = col_geo[2], "Altri metodi" = col_geo[1])) +
  labs(title = "Errore medio assoluto dei sei metodi", subtitle = paste("Verifica sugli ultimi", h, "mesi"),
       x = "MAE [{{unita}}]", y = NULL)
confrontati <- unique(c(p$metodo, "{{rif}}"))
passo <- do.call(rbind, lapply(confrontati, function(m)
  data.frame(passo = passi, errore = abs(torna(tutti[[m]]$f) - verifica), metodo = m)))
g3 <- ggplot(passo, aes(passo, errore, colour = metodo)) + geom_line(linewidth = 0.9) + geom_point(size = 1.8) +
  scale_colour_manual(values = setNames(col_geo[c(2, 1)][seq_along(confrontati)], confrontati)) +
  labs(title = "Errore assoluto per passo di previsione", subtitle = "Metodo scelto e riferimento",
       x = "Passo [mesi]", y = "Errore assoluto [{{unita}}]")
plots <- list(g1, g2, g3)
"""

BASE = dict(ordine='1, 0, 0', stagionale='0, 1, 1', tendenza='FALSE')

MODULE = dict(
    id='M10',
    prerequisites=['M09', 'M10'],
    preparation='Serie temporali mensili, differenze e stagionalità, modelli AR e ARIMA, errore medio assoluto.',
    formula=r'\begin{gathered}\mathrm{MAE}=\dfrac1h\sum_{k=1}^{h}\left|y_{n+k}-\hat y_{n+k\mid n}\right|\\ \hat y^{\,\mathrm{deriva}}_{n+k\mid n}=y_n+k\,\dfrac{y_n-y_1}{n-1},\qquad \hat y_{n+k\mid n}\pm1{,}96\,\hat\sigma_k\end{gathered}',
    formulaExplanation='Ogni metodo produce, all’origine n, le previsioni ŷ per i passi da 1 a h; l’errore medio assoluto le confronta con i valori osservati che il calcolo non ha usato. La deriva prolunga la variazione media fra il primo e l’ultimo valore. La banda al 95% usa la deviazione standard σ̂_k dell’errore al passo k, che per i metodi semplici cresce con l’orizzonte secondo formule note e per Holt-Winters e ARIMA deriva dal modello stimato.',
    controls=[
        dict(key='metodo', type='select', label='Metodo di previsione', value='climatologia',
             options=[dict(value='climatologia', label='Climatologia: media dello stesso mese negli anni di stima'),
                      dict(value='ultimo', label='Ultimo valore osservato'),
                      dict(value='stagionale', label='Stesso mese dell’ultimo anno'),
                      dict(value='deriva', label='Deriva: ultimo valore più la variazione media'),
                      dict(value='holtwinters', label='Holt-Winters con stagione additiva'),
                      dict(value='arima', label='{{arima_label}}')]),
        dict(key='trasformazione', type='select', label='Scala della stima', value='nessuna',
             options=[dict(value='nessuna', label='Valori originali'), dict(value='log', label='Logaritmi, con ritorno alla scala originale')]),
        dict(key='orizzonte', type='number', label='Mesi tenuti da parte per la verifica', value=24, min=12, max=36, step=12),
    ],
    code=CODE,
    limitations=[
        'Una sola origine di previsione fornisce un solo campione di errori: per confrontare i metodi con più sicurezza la verifica va ripetuta da più origini, con una finestra crescente.',
        'Le bande dei metodi semplici presuppongono errori normali con varianza stimata sui dati di stima; con i logaritmi la previsione riportata è la mediana, e la media risulta più alta.',
    ],
    sources=[
        dict(label='Hyndman e Athanasopoulos · Forecasting: principles and practice, 3ª edizione', url='https://otexts.com/fpp3/'),
        dict(label='R · documentazione di arima', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/arima.html'),
        dict(label='R · documentazione di HoltWinters', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/HoltWinters.html'),
    ],
    reading='Con il metodo [[p.metodo]] e la trasformazione [[p.trasformazione]], stimato su [[Mesi di stima]] mesi e verificato sui [[p.orizzonte]] successivi, l’errore medio assoluto vale [[MAE [{{unita}}]]] {{unita}}, pari a [[Rapporto con il MAE {{rif_del}}]] volte quello {{rif_del}}; nei primi tre mesi vale [[MAE dei primi 3 mesi [{{unita}}]]] {{unita}}. Valori osservati entro l’intervallo al 95%: [[Copertura dell’intervallo al 95% [%]]]%; il limite inferiore dell’intervallo scende fino a [[Limite inferiore più basso [{{unita}}]]] {{unita}}. Fra i sei metodi il MAE minimo spetta a [[Metodo con il MAE minimo]].',
    variants=[],
    guide=dict(
        introduction='Prevedere significa usare soltanto le informazioni disponibili all’origine della previsione. La soluzione stima sei metodi sui mesi di stima, li verifica sugli ultimi mesi tenuti da parte, confronta l’errore medio assoluto con quello di un riferimento semplice e controlla quanti valori osservati cadono nell’intervallo al 95%.',
        hints=[
            'Perché la verifica deve usare mesi successivi a tutti quelli di stima? Che cosa accadrebbe estraendo a caso i mesi di verifica dalla serie?',
            'Un metodo complesso che sbaglia quanto la climatologia aggiunge capacità previsionale?',
            'Che cosa accade a una previsione lineare di una grandezza positiva che diminuisce rapidamente?',
        ],
        stages=[
            dict(title='Separare stima e verifica', blocks=[0],
                 explanation='Il codice tiene da parte gli ultimi p$orizzonte valori, costruisce con ts la serie mensile dei mesi di stima e, quando richiesto, passa ai logaritmi naturali; la funzione torna riporta le previsioni nella scala originale. Il controllo sulla positività precede il logaritmo.',
                 observe='Con i parametri iniziali la stima usa [[v0|Mesi di stima]] mesi.'),
            dict(title='Definire i sei metodi di previsione', blocks=[1],
                 explanation='La climatologia prevede per ogni mese la media dello stesso mese negli anni di stima. L’ultimo valore e lo stesso mese dell’anno precedente sono i riferimenti ingenui, la deriva prolunga la variazione media. HoltWinters aggiorna livello, pendenza e stagione con pesi esponenziali; arima stima un modello {{arima_desc}}. Ogni metodo restituisce la previsione e la deviazione standard dell’errore per ciascun passo.',
                 observe='Il metodo con il MAE minimo è [[v0|Metodo con il MAE minimo]].'),
            dict(title='Misurare gli errori sulla verifica', blocks=[2],
                 explanation='Il codice calcola il MAE di tutti i metodi, poi per il metodo scelto l’errore quadratico medio, il MAE dei primi tre mesi, il rapporto con il MAE del riferimento, la copertura dell’intervallo al 95% e i valori più bassi della previsione e della banda. La tabella data conserva previsione e banda per ciascun mese di verifica.',
                 observe='Con il metodo iniziale il MAE vale [[v0|MAE [{{unita}}]]] {{unita}} e l’intervallo al 95% contiene il [[v0|Copertura dell’intervallo al 95% [%]]]% dei valori osservati.'),
            dict(title='Rappresentare previsione, confronto ed errori', blocks=[3],
                 explanation='Il primo grafico riporta gli ultimi anni della serie, la previsione e la banda al 95%, con la linea tratteggiata all’origine. Il secondo ordina i sei metodi per MAE. Il terzo mostra come cresce l’errore assoluto con il passo per il metodo scelto e per il riferimento.',
                 observe='L’errore del metodo scelto varia da un mese all’altro della verifica; il confronto fra metodi si legge sul MAE complessivo e sull’andamento con il passo.'),
        ],
        interpretation=[],
        alternatives=[
            'La validazione con origine mobile ripete stima e verifica da molte origini successive e fornisce una distribuzione degli errori per ciascun passo.',
            'Le previsioni probabilistiche si valutano con punteggi come il CRPS, che confronta l’intera distribuzione prevista con il valore osservato.',
            'Il pacchetto forecast offre auto.arima ed ets, che scelgono il modello con criteri informativi sui soli dati di stima.',
        ],
        pitfalls=[
            'Scegliere il metodo guardando gli errori sulla verifica e riportare poi quegli stessi errori rende ottimistico il risultato.',
            'Il logaritmo richiede una grandezza in scala di rapporti, con uno zero fisico: una temperatura in gradi Celsius non lo è.',
            'Una copertura vicina al 95% su pochi mesi di verifica è compatibile con bande troppo larghe o troppo strette: servono molte verifiche indipendenti.',
        ],
    ),
)

WORLDS = {
    'M10-d': dict(
        planet='Cobalto d', family='gaia', seed=10041,
        title='Prevedere la portata del fiume principale di Cobalto d',
        question='Quale metodo prevede meglio la portata mensile del fiume nei due anni successivi, e quale scala rende l’intervallo di previsione fisicamente coerente?',
        narrative=[
            'Il fiume principale di Cobalto d nasce da montagne innevate: la portata è bassa in inverno, cresce con la fusione della neve in primavera e culmina all’inizio dell’estate. Chi gestisce un serbatoio deve prevedere i volumi dei mesi successivi, e ogni metodo va confrontato con riferimenti semplici: F. Pappenberger e colleghi indicano fra i riferimenti tipici la climatologia e la previsione ingenua.',
            'La serie sintetica riporta la portata media mensile dal 1995 al 2024. Nel generatore il logaritmo decimale della portata segue un ciclo annuale con massimo a giugno e anomalie mensili AR(1) con coefficiente 0,6: un mese più umido della norma tende a essere seguito da un altro mese sopra la media.',
            'S. Harrigan e colleghi trovarono nel Regno Unito che le previsioni basate sullo stato iniziale dei bacini superano la climatologia nella maggior parte dei bacini fino a un anno, con un vantaggio fortemente dipendente dall’orizzonte e dal mese di partenza. L’indagine confronta sei metodi sugli ultimi mesi della serie, tenuti da parte.',
        ],
        steps=[
            'Confronta il MAE della climatologia con quello dei due riferimenti ingenui.',
            'Verifica se il modello ARIMA sui logaritmi migliora la climatologia, in particolare nei primi mesi.',
            'Confronta la banda al 95% della climatologia nella scala originale e nei logaritmi.',
        ],
        limitations=['Serie sintetica: la portata dipende soltanto dal mese e dalle anomalie precedenti; nei fiumi reali la neve accumulata in inverno fornisce un’informazione aggiuntiva sulla piena successiva.'],
        sources=[
            dict(label='Pappenberger e colleghi 2015 · Riferimenti per le previsioni idrologiche', url='https://doi.org/10.1016/j.jhydrol.2015.01.024'),
            dict(label='Harrigan e colleghi 2018 · Capacità previsionale delle portate nel Regno Unito', url='https://doi.org/10.5194/hess-22-2023-2018'),
        ],
        names=dict(BASE, serie='Portata media mensile del fiume', unita='m³/s', rif='climatologia', rif_del='della climatologia',
                   titolo1='Portata del fiume e previsione', ylab='Portata [m³/s]',
                   arima_label='ARIMA(1,0,0)(0,1,1) con periodo 12',
                   arima_desc='ARIMA(1,0,0)(0,1,1)[12], con una differenza stagionale, un termine autoregressivo e una media mobile stagionale'),
        variants=[dict(trasformazione='log'), dict(metodo='stagionale'), dict(metodo='ultimo'), dict(metodo='arima', trasformazione='log')],
        observe={'3': 'Nella scala originale la banda della climatologia scende sotto lo zero nei mesi invernali e ha la stessa ampiezza sopra e sotto la previsione. Le barre mettono la climatologia al primo posto e i due metodi che ignorano il ciclo agli ultimi.'},
        interpretation=[
            'Sugli ultimi 24 mesi la climatologia ottiene il MAE minimo, [[v0|MAE [m³/s]]] m³/s. Ripetere l’anno precedente porta l’errore a [[v2|MAE [m³/s]]] m³/s, [[v2|Rapporto con il MAE della climatologia]] volte quello della climatologia: la media di molti anni filtra le anomalie del singolo anno. L’ultimo valore, che ignora il ciclo, arriva a [[v3|Rapporto con il MAE della climatologia]] volte. Il modello ARIMA sui logaritmi, che sfrutta la memoria delle anomalie, resta vicino alla climatologia, con rapporto [[v4|Rapporto con il MAE della climatologia]]: senza informazioni sulle piogge future, la memoria di un mese si esaurisce in pochi passi.',
            'Nella scala originale il limite inferiore della banda della climatologia scende a [[v0|Limite inferiore più basso [m³/s]]] m³/s, una portata negativa. Sui logaritmi il limite più basso vale [[v1|Limite inferiore più basso [m³/s]]] m³/s e la banda diventa asimmetrica, più ampia verso le piene; la copertura resta del [[v1|Copertura dell’intervallo al 95% [%]]]%, per cui le due bande differiscono per forma e coerenza fisica.',
        ],
        gen=dict(inizio=1995, anni=30, scala='log', livello=1.5, pendenza=0, A1=0.45, A2=0.15, fase=0.42, phi=0.6, sd_ar=0.12, sd_bianco=0.05, cifre=3),
        columns=dict(anno='anno', mese='mese, da 1 a 12', valore='portata media mensile, m³/s'),
        dataset='Serie sintetica di 360 portate medie mensili di un fiume nivale, 1995-2024',
        processing=['log10 della portata = 1,5 + ciclo annuale di ampiezza 0,45 con massimo a giugno + armonica semestrale di 0,15.',
                    'Anomalie AR(1) con coefficiente 0,6 e innovazioni di deviazione standard 0,12 in log10, più rumore bianco di 0,05.'],
        limits=['Nessuna tendenza, nessun evento estremo isolato e nessuna informazione sull’innevamento.'],
    ),
    'M10-f': dict(
        planet='Cobalto f', family='ocean', seed=10061,
        title='Prevedere la temperatura superficiale dell’oceano di Cobalto f',
        question='Fino a quanti mesi la memoria delle anomalie di temperatura superficiale migliora la previsione climatologica?',
        narrative=[
            'Una boa ancorata nell’oceano globale di Cobalto f misura la temperatura superficiale del mare. Oltre al ciclo stagionale, la serie contiene anomalie che durano mesi: C. Frankignoul e K. Hasselmann spiegarono nel 1977 le anomalie di temperatura superficiale come risposta dello strato superficiale oceanico a una forzante atmosferica rapida, simile a un rumore bianco, che produce uno spettro rosso.',
            'La serie sintetica riporta la temperatura media mensile dal 1990 al 2024. Nel generatore la temperatura cresce di 0,02 °C all’anno, il ciclo stagionale ha ampiezza di 3 °C con massimo in agosto e le anomalie seguono un processo AR(1) con coefficiente 0,92 da un mese al successivo.',
            'C. Deser e colleghi mostrarono che alle medie latitudini le anomalie invernali possono persistere oltre un anno, quando lo strato mescolato profondo le conserva sotto la superficie estiva, mentre quelle estive si smorzano in un paio di mesi; nel generatore la memoria è uguale in tutte le stagioni. L’indagine verifica fino a quale orizzonte la memoria delle anomalie migliora la climatologia.',
        ],
        steps=[
            'Confronta il MAE della climatologia e del modello ARIMA su 24 mesi e sui primi tre mesi.',
            'Osserva nel terzo grafico come cresce con il passo l’errore del modello ARIMA.',
            'Ripeti il confronto con 12 mesi di verifica e discuti la dipendenza dall’origine.',
        ],
        limitations=['Serie sintetica: nessuna oscillazione con periodo di alcuni anni e nessuna variazione stagionale della memoria, presenti nelle temperature oceaniche reali.'],
        sources=[
            dict(label='Frankignoul e Hasselmann 1977 · Stochastic climate models, Part II', url='https://doi.org/10.3402/tellusa.v29i4.11362'),
            dict(label='Deser, Alexander e Timlin 2003 · Persistenza delle anomalie di temperatura superficiale', url='https://staff.cgd.ucar.edu/cdeser/docs/deser.sstpersistence.jclim03.pdf'),
        ],
        names=dict(BASE, serie='Temperatura superficiale del mare alla boa', unita='°C', rif='climatologia', rif_del='della climatologia',
                   titolo1='Temperatura superficiale e previsione', ylab='Temperatura [°C]',
                   arima_label='ARIMA(1,0,0)(0,1,1) con periodo 12',
                   arima_desc='ARIMA(1,0,0)(0,1,1)[12], con una differenza stagionale, un termine autoregressivo e una media mobile stagionale'),
        variants=[dict(metodo='arima'), dict(metodo='arima', orizzonte=12), dict(metodo='holtwinters'), dict(metodo='ultimo')],
        observe={'3': 'Le barre mettono la climatologia al primo posto su 24 mesi e l’ultimo valore all’ultimo. Scegliendo il modello ARIMA, il terzo grafico mostra errori di pochi centesimi di grado nei primi due mesi, che dal terzo mese superano quelli della climatologia nella maggior parte dei passi.'},
        interpretation=[
            'Su 24 mesi la climatologia ha MAE [[v0|MAE [°C]]] °C e il modello ARIMA [[v1|MAE [°C]]] °C. Nei primi tre mesi l’ordine si inverte: l’ARIMA sbaglia in media di [[v1|MAE dei primi 3 mesi [°C]]] °C, la climatologia di [[v0|MAE dei primi 3 mesi [°C]]] °C. Con coefficiente 0,92 al mese un’anomalia conserva dopo un anno circa il 37% del valore iniziale, e il vantaggio della memoria si riduce lungo l’orizzonte.',
            'Holt-Winters ottiene nei primi tre mesi un errore di [[v3|MAE dei primi 3 mesi [°C]]] °C, inferiore anche a quello dell’ARIMA, e su 24 mesi arriva a [[v3|MAE [°C]]] °C. Con 12 mesi di verifica il rapporto fra ARIMA e climatologia vale [[v2|Rapporto con il MAE della climatologia]] e il MAE minimo spetta a [[v2|Metodo con il MAE minimo]]: una sola origine fornisce una graduatoria che cambia con il periodo di verifica. L’ultimo valore, privo del ciclo stagionale, ha un MAE [[v4|Rapporto con il MAE della climatologia]] volte quello della climatologia.',
        ],
        gen=dict(inizio=1990, anni=35, scala='lineare', livello=18, pendenza=0.02, A1=3.0, A2=0.3, fase=0.62, phi=0.92, sd_ar=0.18, sd_bianco=0.1, cifre=2),
        columns=dict(anno='anno', mese='mese, da 1 a 12', valore='temperatura superficiale media mensile, °C'),
        dataset='Serie sintetica di 420 temperature superficiali medie mensili, 1990-2024',
        processing=['Temperatura = 18 °C + 0,02 °C/anno per il tempo + ciclo annuale di ampiezza 3 °C con massimo in agosto + armonica semestrale di 0,3 °C.',
                    'Anomalie AR(1) con coefficiente 0,92 e innovazioni di deviazione standard 0,18 °C, più rumore bianco di 0,1 °C.'],
        limits=['Nessuna oscillazione pluriennale, nessuna variazione stagionale della persistenza.'],
    ),
    'M10-b': dict(
        planet='Cobalto b', family='acid', seed=10021,
        title='Prevedere il biossido di zolfo sopra le nubi di Cobalto b',
        question='Come continuerà il calo del biossido di zolfo sopra le nubi di Cobalto b nei due anni successivi, e quale scala evita previsioni prive di senso fisico?',
        narrative=[
            'L’atmosfera acida di Cobalto b contiene biossido di zolfo, che sopra le nubi viene distrutto dalla luce solare e deve essere rifornito dal basso. Su Venere lo spettrometro della sonda Pioneer Venus registrò fra il 1978 e il 1986 un calo del biossido di zolfo alla sommità delle nubi da circa 100 a circa 10 ppb, interpretato come declino dopo un’iniezione dagli strati profondi, forse vulcanica.',
            'Venus Express osservò un calo di un ordine di grandezza anche fra il 2007 e il 2012, ed E. Marcq e colleghi conclusero che le iniezioni di biossido di zolfo sopra le nubi si ripetono su scale di decenni. Il campione sintetico riporta le medie mensili su Cobalto b dal 2010 al 2021: nel generatore la concentrazione diminuisce di un fattore 10 ogni 9 anni circa, con anomalie AR(1) di coefficiente 0,7 nei logaritmi e senza alcun ciclo stagionale.',
            'La domanda riguarda i 24 mesi successivi alla fine della serie di stima. Una tendenza al ribasso prolungata in linea retta può portare a concentrazioni negative; la stessa tendenza descritta nei logaritmi corrisponde a un calo di una frazione costante ogni mese.',
        ],
        steps=[
            'Confronta la deriva nei valori originali e nei logaritmi.',
            'Verifica se le previsioni centrali e le bande restano positive.',
            'Confronta il modello ARIMA con tendenza nelle due scale e con l’ultimo valore.',
        ],
        limitations=['Serie sintetica: il calo è regolare per tutto il periodo, mentre una nuova iniezione interromperebbe la tendenza senza preavviso nei dati.'],
        sources=[
            dict(label='Esposito e colleghi 1988 · Sulfur dioxide at the Venus cloud tops, 1978-1986', url='https://doi.org/10.1029/88JD01651'),
            dict(label='Marcq e colleghi 2013 · Variazioni del biossido di zolfo sopra le nubi di Venere', url='https://doi.org/10.1038/ngeo1650'),
        ],
        names=dict(BASE, tendenza='TRUE', stagionale='0, 0, 0', serie='Biossido di zolfo sopra le nubi', unita='ppb',
                   rif='ultimo', rif_del='dell’ultimo valore', titolo1='Biossido di zolfo sopra le nubi', ylab='SO₂ [ppb]',
                   arima_label='ARIMA(1,0,0) con tendenza lineare',
                   arima_desc='AR(1) attorno a una tendenza lineare nel tempo, passata come regressore esterno'),
        control_values=dict(metodo=dict(value='deriva')),
        variants=[dict(trasformazione='log'), dict(metodo='ultimo'), dict(metodo='arima', trasformazione='log'), dict(metodo='arima')],
        observe={'3': 'Nella scala originale la deriva scende sotto lo zero prima della fine della verifica e la banda si allarga verso valori negativi ampi. L’errore della deriva cresce con il passo, mentre quello dell’ultimo valore resta contenuto.'},
        interpretation=[
            'Prolungando in linea retta la variazione media, la deriva prevede valori centrali che scendono fino a [[v0|Previsione centrale più bassa [ppb]]] ppb, e il suo MAE, [[v0|MAE [ppb]]] ppb, vale [[v0|Rapporto con il MAE dell’ultimo valore]] volte quello dell’ultimo valore. Sui logaritmi la stessa deriva diventa un calo di una frazione costante al mese: il MAE scende a [[v1|MAE [ppb]]] ppb, il minimo fra i metodi, e la banda resta positiva, con limite inferiore [[v1|Limite inferiore più basso [ppb]]] ppb.',
            'Anche l’ARIMA con tendenza lineare dipende dalla scala: [[v4|MAE [ppb]]] ppb sui valori originali e [[v3|MAE [ppb]]] ppb sui logaritmi. L’ultimo valore, con MAE [[v2|MAE [ppb]]] ppb, ignora la tendenza: la sua previsione centrale resta positiva, mentre nella scala originale la banda scende fino a [[v2|Limite inferiore più basso [ppb]]] ppb. Un calo esponenziale richiede una scala in cui la tendenza sia lineare.',
        ],
        gen=dict(inizio=2010, anni=12, scala='log', livello=1.78, pendenza=-0.11, A1=0, A2=0, fase=0, phi=0.7, sd_ar=0.06, sd_bianco=0.04, cifre=3),
        columns=dict(anno='anno terrestre', mese='mese terrestre, da 1 a 12', valore='rapporto di mescolamento medio del biossido di zolfo sopra le nubi, ppb'),
        dataset='Serie sintetica di 144 medie mensili del biossido di zolfo sopra le nubi, 2010-2021',
        processing=['log10 della concentrazione = 1,78 − 0,11 per anno trascorso, cioè da circa 60 ppb con un calo di un fattore 10 in 9 anni.',
                    'Anomalie AR(1) con coefficiente 0,7 e innovazioni di deviazione standard 0,06 in log10, più rumore bianco di 0,04.'],
        limits=['Nessuna variazione con la latitudine o con l’ora locale, nessuna nuova iniezione.'],
    ),
}
