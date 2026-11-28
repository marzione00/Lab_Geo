# M19 · Datazioni: media pesata, MSWD, esclusione degli scarti, incertezze interna, esterna e sistematica.
CODE = r"""# {{campione}}: ogni riga è un'analisi con età ed errore standard analitico (1σ) in {{u}}.
d <- observations
stopifnot(all(c("analisi", "eta", "sigma") %in% names(d)), !anyNA(d$eta), all(d$sigma > 0), nrow(d) >= 4)

# Media pesata con pesi 1/σ², errore standard interno e MSWD; esclusione iterativa facoltativa
# dell'analisi con lo scarto normalizzato più grande finché tutti gli scarti restano sotto la soglia.
pesata <- function(x, s) {
  w <- 1 / s^2
  m <- sum(w * x) / sum(w)
  list(m = m, se = sqrt(1 / sum(w)), mswd = sum(w * (x - m)^2) / (length(x) - 1))
}
usa <- rep(TRUE, nrow(d))
if (p$esclusione == "iterativa") repeat {
  r <- pesata(d$eta[usa], d$sigma[usa])
  z <- abs(d$eta - r$m) / d$sigma
  z[!usa] <- 0
  if (max(z) <= p$soglia || sum(usa) <= 4) break
  usa[which.max(z)] <- FALSE
}
r <- pesata(d$eta[usa], d$sigma[usa])
gl <- sum(usa) - 1

# Incertezza al 95%: interna con il quantile normale, oppure esterna, moltiplicata per la radice dell'MSWD
# quando supera 1 e con il quantile di Student; la parte sistematica si somma in quadratura.
esterna <- p$incertezza == "esterna" && r$mswd > 1
semi_analitica <- if (esterna) qt(0.975, gl) * r$se * sqrt(r$mswd) else qnorm(0.975) * r$se
semi <- sqrt(semi_analitica^2 + (qnorm(0.975) * p$sistematica / 100 * r$m)^2)
eccesso <- if (r$mswd <= 1) 0 else uniroot(function(t) pesata(d$eta[usa], sqrt(d$sigma[usa]^2 + t^2))$mswd - 1,
                                         c(0, 10 * sd(d$eta[usa]) + max(d$sigma)))$root
metrics <- metric(
  "Analisi" = nrow(d),
  "Analisi usate" = sum(usa),
  "Analisi escluse" = sum(!usa),
  "Media pesata [{{u}}]" = f(r$m, 5),
  "Errore standard interno [{{u}}]" = f(r$se, 3),
  "Semiampiezza al 95% [{{u}}]" = f(semi, 3),
  "MSWD" = f(r$mswd),
  "Limite superiore accettabile dell’MSWD" = f(1 + 2 * sqrt(2 / gl)),
  "p del test chi quadrato" = if (pchisq(r$mswd * gl, gl, lower.tail = FALSE) < 0.001) "< 0.001" else
    f(pchisq(r$mswd * gl, gl, lower.tail = FALSE), 2),
  "Dispersione in eccesso [{{u}}]" = f(eccesso, 3),
  "Media aritmetica [{{u}}]" = f(mean(d$eta[usa]), 5),
  "Mediana [{{u}}]" = f(median(d$eta[usa]), 5)
)
data <- data.frame(d, usata = usa, scarto_normalizzato = round((d$eta - r$m) / d$sigma, 3))

# Età ordinate con barre a 2σ e fascia della media; densità come somma di curve normali; grafico radiale
# semplificato, con lo scarto normalizzato in funzione della precisione 1/σ.
o <- order(d$eta)
pt <- data.frame(rango = seq_along(o), eta = d$eta[o], sigma = d$sigma[o],
                 stato = ifelse(usa[o], "Usata", "Esclusa"))
g1 <- ggplot(pt, aes(rango, eta, colour = stato)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = r$m - semi, ymax = r$m + semi, fill = col_geo[1],
           alpha = 0.15) +
  geom_hline(yintercept = r$m, colour = col_geo[1]) +
  geom_errorbar(aes(ymin = eta - 2 * sigma, ymax = eta + 2 * sigma), width = 0) + geom_point(size = 2) +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2])) +
  labs(title = "Età ordinate", subtitle = "Barre: ±2σ · fascia: media pesata con semiampiezza al 95%",
       x = "Rango", y = "Età [{{u}}]")
griglia <- seq(min(d$eta - 3 * d$sigma), max(d$eta + 3 * d$sigma), length.out = 400)
dens <- function(sel) sapply(griglia, function(t) mean(dnorm(t, d$eta[sel], d$sigma[sel])))
dd <- data.frame(eta = rep(griglia, 2), densita = c(dens(rep(TRUE, nrow(d))), dens(usa)),
                 insieme = rep(c("Tutte le analisi", "Analisi usate"), each = length(griglia)))
g2 <- ggplot(dd, aes(eta, densita, colour = insieme)) + geom_line(linewidth = 1) +
  geom_vline(xintercept = r$m, linetype = "dashed", colour = "grey40") +
  scale_colour_manual(values = c("Tutte le analisi" = col_geo[2], "Analisi usate" = "#122D3B")) +
  labs(title = "Densità delle età", subtitle = "Somma di curve normali · tratteggio: media pesata",
       x = "Età [{{u}}]", y = "Densità")
radiale <- data.frame(prec = 1 / d$sigma, z = (d$eta - r$m) / d$sigma, stato = ifelse(usa, "Usata", "Esclusa"))
g3 <- ggplot(radiale, aes(prec, z, colour = stato)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = -2, ymax = 2, fill = "grey80", alpha = 0.3) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2])) +
  labs(title = "Scarti normalizzati", subtitle = "Fascia: ±2 · ascissa: precisione dell’analisi",
       x = "Precisione 1/σ [1/{{u}}]", y = "(età − media pesata) / σ")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M19',
    prerequisites=['M05', 'M19'],
    preparation='Media pesata, propagazione delle incertezze, distribuzione chi quadrato, quantili di Student.',
    formula=r'\begin{gathered}\bar t=\dfrac{\sum_i t_i/\sigma_i^2}{\sum_i 1/\sigma_i^2},\qquad \sigma_{\bar t}=\left(\sum_i \dfrac{1}{\sigma_i^2}\right)^{-1/2},\qquad \mathrm{MSWD}=\dfrac{1}{n-1}\sum_i\dfrac{(t_i-\bar t)^2}{\sigma_i^2}\\ \mathrm{MSWD}\le 1+2\sqrt{\dfrac{2}{n-1}},\qquad z_i=\dfrac{t_i-\bar t}{\sigma_i}\end{gathered}',
    formulaExplanation='La media pesata dà a ogni analisi un peso inversamente proporzionale alla varianza analitica, e il suo errore standard interno deriva soltanto dalle incertezze dichiarate. L’MSWD confronta la dispersione osservata con quella attesa: vale in media 1 se le analisi misurano la stessa età con le incertezze indicate, e secondo I. Wendt e C. Carl valori oltre 1 + 2√(2/(n − 1)) hanno probabilità inferiore al 5% sotto questa ipotesi. Lo scarto normalizzato z misura la distanza di un’analisi dalla media in unità della sua incertezza.',
    controls=[
        dict(key='esclusione', type='select', label='Analisi anomale', value='nessuna',
             options=[dict(value='nessuna', label='Nessuna esclusione'), dict(value='iterativa', label='Esclusione iterativa oltre la soglia')]),
        dict(key='soglia', type='number', label='Soglia dello scarto normalizzato', value=2.5, min=1.5, max=4, step=0.5),
        dict(key='incertezza', type='select', label='Incertezza della media', value='interna',
             options=[dict(value='interna', label='Interna, dalle incertezze analitiche'), dict(value='esterna', label='Esterna, scalata con la radice dell’MSWD')]),
        dict(key='sistematica', type='number', label='Incertezza sistematica a 1σ [%]', value=0, min=0, max=10, step=0.1),
    ],
    code=CODE,
    limitations=[
        'L’esclusione iterativa è simmetrica e puramente statistica: un processo geologico che sposta le età in una sola direzione richiede un criterio indipendente, come la morfologia dei cristalli o la posizione dei campioni.',
        'Le incertezze analitiche sono trattate come indipendenti; una parte comune a tutte le analisi, come la taratura, va sommata a parte come incertezza sistematica.',
        'La media pesata presuppone una sola età vera; con popolazioni di età diverse il risultato cade fra di esse e può non rappresentarne nessuna.',
    ],
    sources=[dict(label='Wendt e Carl 1991 · The statistical distribution of the mean squared weighted deviation, Chemical Geology 86', url='https://doi.org/10.1016/0168-9622(91)90010-T')],
    reading='Con [[Analisi usate]] analisi su [[Analisi]] ([[Analisi escluse]] escluse) la media pesata vale [[Media pesata [{{u}}]]] {{u}}, con errore standard interno [[Errore standard interno [{{u}}]]] {{u}} e semiampiezza al 95% di [[Semiampiezza al 95% [{{u}}]]] {{u}} con incertezza [[p.incertezza]]; componente sistematica: [[p.sistematica]]%. L’MSWD vale [[MSWD]], contro un limite superiore accettabile di [[Limite superiore accettabile dell’MSWD]]; p del test chi quadrato: [[p del test chi quadrato]]; dispersione in eccesso: [[Dispersione in eccesso [{{u}}]]] {{u}}. Media aritmetica e mediana delle analisi usate valgono [[Media aritmetica [{{u}}]]] e [[Mediana [{{u}}]]] {{u}}.',
    variants=[],
    guide=dict(
        introduction='Più analisi dello stesso campione raramente coincidono. La soluzione combina le età con la media pesata, verifica con l’MSWD se la dispersione è spiegata dalle incertezze analitiche, esclude facoltativamente le analisi anomale, distingue incertezza interna, esterna e sistematica e rappresenta le età con i grafici usati in geocronologia.',
        hints=[
            'Perché un’analisi con incertezza piccola deve pesare più di una con incertezza grande?',
            'Che cosa indica un MSWD molto maggiore di 1, e che cosa uno molto minore di 1?',
            'Un processo geologico che ringiovanisce soltanto alcuni campioni produce scarti simmetrici attorno alla media?',
        ],
        stages=[
            dict(title='Controllare le analisi', blocks=[0],
                 explanation='Il codice verifica colonne, valori mancanti, incertezze positive e un numero minimo di quattro analisi.',
                 observe='Il file contiene [[v0|Analisi]] analisi.'),
            dict(title='Calcolare la media pesata ed escludere gli scarti', blocks=[1],
                 explanation='pesata calcola media, errore standard interno e MSWD con pesi 1/σ². Con l’esclusione iterativa il codice ricalcola la media, individua l’analisi con lo scarto normalizzato più grande e la esclude se supera la soglia, fermandosi quando tutti gli scarti rientrano o quando restano quattro analisi.',
                 observe='Con i parametri iniziali la media pesata vale [[v0|Media pesata [{{u}}]]] {{u}} con MSWD [[v0|MSWD]].'),
            dict(title='Valutare incertezze e dispersione', blocks=[2],
                 explanation='L’incertezza interna usa il quantile della normale; quella esterna moltiplica l’errore per la radice dell’MSWD, quando supera 1, e usa il quantile di Student con n − 1 gradi di libertà. La componente sistematica si somma in quadratura. La dispersione in eccesso è la deviazione standard aggiuntiva che, sommata alle incertezze analitiche, porta l’MSWD a 1, e uniroot la trova numericamente.',
                 observe='Con i parametri iniziali la semiampiezza al 95% vale [[v0|Semiampiezza al 95% [{{u}}]]] {{u}}.'),
            dict(title='Rappresentare età e scarti', blocks=[3],
                 explanation='Il primo grafico ordina le età con barre di due errori standard e mostra la fascia della media pesata. Il secondo somma una curva normale per ogni analisi, con e senza le analisi escluse. Il terzo riporta gli scarti normalizzati in funzione della precisione: le analisi coerenti con la media stanno nella fascia fra −2 e 2.',
                 observe='Le analisi lontane dalla media escono dalla fascia degli scarti normalizzati.'),
        ],
        interpretation=[],
        alternatives=[
            'Il pacchetto IsoplotR calcola medie pesate con dispersione in eccesso, test di omogeneità e grafici radiali per molti sistemi di datazione.',
            'I modelli a mistura finita separano popolazioni di età diverse, per esempio cristalli ereditati e cristalli dell’evento datato.',
            'Per la luminescenza il modello dell’età centrale stima insieme età e sovradispersione, e il modello dell’età minima isola i granuli meglio sbiancati.',
        ],
        pitfalls=[
            'Riportare l’errore standard interno quando l’MSWD supera di molto 1: la dispersione reale è più grande di quella dichiarata.',
            'Escludere analisi finché l’MSWD diventa accettabile senza una ragione geologica: un MSWD accettabile non garantisce un’età accurata.',
            'Confondere la semiampiezza analitica con l’incertezza totale, trascurando la parte sistematica comune a tutte le analisi.',
        ],
    ),
)

COLS = dict(analisi='identificativo dell’analisi')

WORLDS = {
    'M19-b': dict(
        planet='Eone b', family='plains', seed=19021,
        title='L’età di un deposito fluviale di Eone b con aliquote parzialmente sbiancate',
        question='Quando si è deposta la sabbia di un terrazzo fluviale di Eone b, se alcune aliquote non sono state esposte abbastanza alla luce prima della sepoltura?',
        narrative=[
            'Un campione di sabbia di un terrazzo fluviale di Eone b è stato datato con la luminescenza otticamente stimolata su 24 aliquote di quarzo. Ogni aliquota fornisce un’età in migliaia di anni con un errore standard analitico fra il 5 e l’8%.',
            'R. K. Smedley e G. K. A. Skirrow ricordano che nei depositi fluviali l’esposizione alla luce prima della sepoltura può essere incompleta, per cui una parte dei granuli conserva un segnale precedente e restituisce età troppo antiche. Nel generatore il deposito ha 12,0 ka e cinque aliquote sono più antiche di una quantità da 2 a 6 ka; tutte hanno anche una dispersione aggiuntiva di 0,3 ka.',
            'L’indagine confronta la media pesata di tutte le aliquote con quella ottenuta escludendo gli scarti, e l’incertezza interna con quella esterna.',
        ],
        steps=[
            'Leggi media pesata, MSWD e limite accettabile con tutte le aliquote.',
            'Attiva l’esclusione iterativa e confronta media e MSWD.',
            'Confronta la semiampiezza interna con quella esterna.',
        ],
        limitations=['Campione sintetico: le età delle aliquote derivano qui direttamente da un modello, mentre in laboratorio si misurano dosi equivalenti e si dividono per il tasso di dose.'],
        sources=[dict(label='Smedley e Skirrow · Luminescence dating in fluvial settings: overcoming the challenge of partial bleaching', url='https://core.ac.uk/download/323057682.pdf')],
        names=dict(campione='Aliquote di quarzo datate con la luminescenza otticamente stimolata', u='ka'),
        variants=[dict(esclusione='iterativa'), dict(incertezza='esterna'), dict(esclusione='iterativa', incertezza='esterna')],
        observe={'3': 'Nel grafico delle età ordinate le aliquote più antiche escono dalla fascia della media, e la densità di tutte le analisi ha una coda verso età più antiche; nel grafico degli scarti normalizzati i punti fuori dalla fascia fra −2 e 2 stanno soprattutto dal lato positivo.'},
        interpretation=[
            'Con tutte le aliquote la media pesata vale [[v0|Media pesata [ka]]] ka, con MSWD [[v0|MSWD]] contro un limite accettabile di [[v0|Limite superiore accettabile dell’MSWD]] e valore p del test chi quadrato inferiore a 0,001: la dispersione supera quella spiegata dalle incertezze analitiche, con una dispersione in eccesso di [[v0|Dispersione in eccesso [ka]]] ka. La media aritmetica, [[v0|Media aritmetica [ka]]] ka, supera la mediana, [[v0|Mediana [ka]]] ka, perché le aliquote parzialmente sbiancate formano una coda verso età più antiche.',
            'L’esclusione iterativa con soglia 2,5 elimina [[v1|Analisi escluse]] aliquote, tutte fra quelle parzialmente sbiancate del generatore, e porta la media pesata a [[v1|Media pesata [ka]]] ka con MSWD [[v1|MSWD]], vicina ai 12,0 ka del generatore; una quinta aliquota sbiancata, spostata di 2 ka, resta nel campione. Qui l’esclusione si giustifica con un processo noto che agisce in una sola direzione, verso età più antiche.',
            'Con tutte le aliquote la semiampiezza al 95% vale [[v0|Semiampiezza al 95% [ka]]] ka con incertezza interna e [[v2|Semiampiezza al 95% [ka]]] ka con incertezza esterna, che tiene conto della dispersione osservata. Dopo l’esclusione l’MSWD è vicino a 1 e le due incertezze quasi coincidono, [[v1|Semiampiezza al 95% [ka]]] e [[v3|Semiampiezza al 95% [ka]]] ka.',
        ],
        gen=dict(n=24, eta=12.0, rel=[5, 8], scarti=[2.0, 3.0, 4.5, 6.0, 2.5], extra=0.3, prefisso='A', cifre=2),
        columns=dict(COLS, analisi='identificativo dell’aliquota', eta='età, migliaia di anni (ka)', sigma='errore standard analitico a 1σ, ka'),
        dataset='Campione sintetico di 24 età di luminescenza di aliquote di quarzo',
        processing=['Età vera 12,0 ka; cinque aliquote spostate di 2,0, 3,0, 4,5, 6,0 e 2,5 ka verso età più antiche.',
                    'Errore standard relativo uniforme fra il 5 e l’8% dell’età vera; età estratte da una normale con deviazione standard pari alla radice di σ² + 0,3².',
                    'Valori arrotondati a 0,01 ka e righe in ordine casuale.'],
        limits=['Nessun errore sul tasso di dose, nessuna correlazione fra aliquote.'],
    ),
    'M19-c': dict(
        planet='Eone c', family='swamp', seed=19031,
        title='Otto datazioni al radiocarbonio di un livello di torba di Eone c',
        question='Le otto datazioni al radiocarbonio dello stesso livello di torba di Eone c sono compatibili con un’unica età, e quale età combinata se ne ricava?',
        narrative=[
            'Un livello di torba alla base di una palude di Eone c è stato datato otto volte, con campioni prelevati dallo stesso orizzonte e misurati da laboratori diversi. Le età sono espresse in anni radiocarbonio prima del presente, con errori standard da circa 30 a 50 anni.',
            'G. K. Ward e S. R. Wilson hanno proposto procedure esplicite per confrontare più datazioni al radiocarbonio e per combinarle in un’età unica quando il confronto non indica differenze significative. Nel generatore l’età vera è 4520 anni BP e un campione, contaminato da radici più recenti, risulta più giovane di 210 anni.',
            'L’indagine verifica l’omogeneità delle otto datazioni con il test chi quadrato, individua la datazione discordante e confronta l’età combinata prima e dopo la sua esclusione.',
        ],
        steps=[
            'Leggi MSWD e valore p del test chi quadrato con tutte le datazioni.',
            'Attiva l’esclusione iterativa e individua la datazione esclusa.',
            'Confronta l’età combinata con la media aritmetica e con la mediana.',
        ],
        limitations=['Campione sintetico: le età restano in anni radiocarbonio, e la conversione in anni di calendario richiede una curva di calibrazione.'],
        sources=[dict(label='Ward e Wilson 1978 · Procedures for comparing and combining radiocarbon age determinations: a critique, Archaeometry 20', url='https://doi.org/10.1111/j.1475-4754.1978.tb00208.x')],
        names=dict(campione='Datazioni al radiocarbonio dello stesso livello di torba', u='anni BP'),
        variants=[dict(esclusione='iterativa'), dict(incertezza='esterna')],
        observe={'3': 'Nel grafico delle età ordinate la datazione più giovane cade lontano dalle altre, che si sovrappongono entro le loro barre, e nel grafico degli scarti normalizzati è l’unica fuori dalla fascia fra −2 e 2.'},
        interpretation=[
            'Con tutte le datazioni l’MSWD vale [[v0|MSWD]], oltre il limite accettabile di [[v0|Limite superiore accettabile dell’MSWD]], e il test chi quadrato dà un valore p inferiore a 0,001: secondo la procedura di Ward e Wilson le otto datazioni non vanno combinate così come sono. La datazione R02, 4324 anni BP, dista dalla media pesata di [[v0|Media pesata [anni BP]]] anni BP più di quattro volte il suo errore standard.',
            'Escludendo R02 l’MSWD scende a [[v1|MSWD]], con p = [[v1|p del test chi quadrato]], e l’età combinata vale [[v1|Media pesata [anni BP]]] anni BP con semiampiezza al 95% di [[v1|Semiampiezza al 95% [anni BP]]] anni, compatibile con i 4520 anni del generatore. Un MSWD inferiore a 1 indica incertezze dichiarate, se mai, un po’ ampie.',
            'La mediana, [[v0|Mediana [anni BP]]] anni BP, risente poco della datazione contaminata, mentre media pesata e media aritmetica scendono a [[v0|Media pesata [anni BP]]] e [[v0|Media aritmetica [anni BP]]] anni BP. Con incertezza esterna e tutte le datazioni la semiampiezza sale a [[v2|Semiampiezza al 95% [anni BP]]] anni: allargare l’intervallo riconosce la dispersione e lascia la stima spostata dalla datazione contaminata, per cui una causa nota di errore richiede un’esclusione motivata.',
        ],
        gen=dict(n=8, eta=4520, rel=[0.7, 1.1], scarti=[-210], extra=0, prefisso='R', cifre=0),
        columns=dict(COLS, analisi='identificativo della datazione', eta='età radiocarbonio, anni prima del presente (BP)', sigma='errore standard a 1σ, anni'),
        dataset='Campione sintetico di 8 datazioni al radiocarbonio dello stesso orizzonte',
        processing=['Età vera 4520 anni BP; una datazione spostata di 210 anni verso età più giovani.',
                    'Errore standard relativo uniforme fra lo 0,7 e l’1,1% dell’età vera; età normali con quella deviazione standard.',
                    'Valori arrotondati all’anno e righe in ordine casuale.'],
        limits=['Nessuna differenza sistematica fra laboratori, nessuna calibrazione.'],
    ),
    'M19-e': dict(
        planet='Eone e', family='arctic', seed=19051,
        title='I massi di una morena di Eone e e la sua età di esposizione',
        question='Quando si è formata la morena frontale di Eone e, se alcuni massi hanno ereditato nuclidi da esposizioni precedenti e altri sono emersi dal sedimento dopo la deposizione?',
        narrative=[
            'Sulla cresta di una morena frontale di Eone e sono stati campionati 12 massi per datarne l’esposizione con il berillio-10. Ogni età ha un errore standard analitico fra il 3 e il 4%.',
            'P. J. Applegate e colleghi hanno modellato due processi che disperdono le età dei massi di una morena: la degradazione del versante, che porta in superficie massi prima sepolti e produce età troppo giovani, e l’eredità, cioè l’arrivo di massi con nuclidi accumulati in esposizioni precedenti, che produce età troppo antiche. Nel generatore la morena ha 15,0 ka, due massi sono più antichi di 3 e di 6 ka e tre più giovani di 1,5, 2,5 e 4 ka.',
            'L’indagine confronta la media pesata di tutti i massi con quella ottenuta dopo l’esclusione iterativa, valuta l’effetto di un’incertezza sistematica sul tasso di produzione e discute quale età attribuire alla morena.',
        ],
        steps=[
            'Leggi MSWD e dispersione in eccesso con tutti i massi.',
            'Attiva l’esclusione iterativa e confronta la media con i 15,0 ka del generatore.',
            'Aggiungi un’incertezza sistematica del 5% e confronta la semiampiezza.',
        ],
        limitations=['Campione sintetico: le età reali dipendono anche da erosione della superficie, copertura nevosa e scelta del modello di produzione, qui assenti.'],
        sources=[dict(label='Applegate e colleghi 2012 · Improved moraine age interpretations through explicit matching of geomorphic process models to cosmogenic nuclide measurements, Quaternary Research', url='https://pure.psu.edu/en/publications/improved-moraine-age-interpretations-through-explicit-matching-of/')],
        names=dict(campione='Età di esposizione al berillio-10 dei massi di una morena', u='ka'),
        variants=[dict(esclusione='iterativa'), dict(incertezza='esterna'), dict(esclusione='iterativa', sistematica=5)],
        observe={'3': 'Le età ordinate coprono un intervallo ampio, con massi lontani dalla media su entrambi i lati; la densità di tutte le analisi ha più massimi, e gli scarti normalizzati escono dalla fascia sia sopra sia sotto.'},
        interpretation=[
            'Con tutti i massi l’MSWD vale [[v0|MSWD]] e la dispersione in eccesso [[v0|Dispersione in eccesso [ka]]] ka: le età non descrivono un’unica popolazione con le incertezze analitiche dichiarate. La media pesata, [[v0|Media pesata [ka]]] ka, è più bassa dei 15,0 ka del generatore.',
            'L’esclusione iterativa elimina [[v1|Analisi escluse]] massi e porta l’MSWD a [[v1|MSWD]], un valore accettabile, mentre la media pesata cambia appena, a [[v1|Media pesata [ka]]] ka. Fra i massi esclusi ci sono i due ereditati e due dei tre emersi tardi, ma anche un masso corretto, e resta nel campione un masso ringiovanito di 1,5 ka. Un criterio simmetrico rimuove scarti in entrambe le direzioni, mentre i due processi hanno effetti opposti e frequenze diverse: un MSWD accettabile convive così con un’età sottostimata di quasi un millennio.',
            'Con l’esclusione e un’incertezza sistematica del 5%, legata al tasso di produzione, la semiampiezza sale da [[v1|Semiampiezza al 95% [ka]]] a [[v3|Semiampiezza al 95% [ka]]] ka e l’intervallo comprende i 15,0 ka del generatore: per le età di esposizione la parte sistematica domina l’incertezza totale. Applegate e colleghi mostrano che la forma della distribuzione delle età aiuta a stabilire se su una morena prevalga la degradazione o l’eredità.',
        ],
        gen=dict(n=12, eta=15.0, rel=[3, 4], scarti=[3.0, 6.0, -1.5, -2.5, -4.0], extra=0, prefisso='M', cifre=2),
        columns=dict(COLS, analisi='identificativo del masso', eta='età di esposizione, migliaia di anni (ka)', sigma='errore standard analitico a 1σ, ka'),
        dataset='Campione sintetico di 12 età di esposizione di massi di una morena',
        processing=['Età vera 15,0 ka; due massi spostati di 3,0 e 6,0 ka verso età più antiche e tre di 1,5, 2,5 e 4,0 ka verso età più giovani.',
                    'Errore standard relativo uniforme fra il 3 e il 4% dell’età vera; età normali con quella deviazione standard.',
                    'Valori arrotondati a 0,01 ka e righe in ordine casuale.'],
        limits=['Nessuna erosione delle superfici, nessuna copertura nevosa, nessuna incertezza sul tasso di produzione nei dati.'],
    ),
    'M19-f': dict(
        planet='Eone f', family='rocky', seed=19061,
        title='Zirconi ereditati e perdita di piombo in un tufo di Eone f',
        question='Quale età di eruzione indicano gli zirconi di un tufo di Eone f, e un MSWD accettabile garantisce che l’età sia accurata?',
        narrative=[
            'Da un livello di tufo di Eone f sono stati datati 30 zirconi con il metodo U-Pb, con errori standard analitici fra lo 0,12 e lo 0,2% dell’età. Alcuni zirconi possono essere cristallizzati prima dell’eruzione, altri possono aver perso piombo dopo.',
            'I. Wendt e C. Carl hanno ricavato la distribuzione dell’MSWD: il suo valore atteso è 1 e la sua deviazione standard vale √(2/f), con f gradi di libertà. P. Vermeesch osserva che la media pesata può essere fuorviante quando le età vere dei cristalli non coincidono. Nel generatore l’eruzione ha 250,0 Ma, quattro zirconi sono più antichi di una quantità da 1,2 a 3 Ma e due più giovani di 1,0 e 1,8 Ma per perdita di piombo.',
            'L’indagine confronta la media pesata prima e dopo l’esclusione iterativa, valuta l’MSWD rispetto al limite accettabile e aggiunge un’incertezza sistematica dello 0,1%.',
        ],
        steps=[
            'Leggi media pesata e MSWD con tutti gli zirconi.',
            'Attiva l’esclusione iterativa e confronta la media con i 250,0 Ma del generatore.',
            'Aggiungi un’incertezza sistematica dello 0,1% e confronta la semiampiezza.',
        ],
        limitations=['Campione sintetico: le età U-Pb reali derivano da due sistemi di decadimento, e la concordanza fra i due aiuta a riconoscere la perdita di piombo.'],
        sources=[dict(label='Vermeesch 2025 · High MSWDs are not the problem, low ones are, National Science Review', url='https://doi.org/10.1093/nsr/nwaf036')],
        names=dict(campione='Età U-Pb di singoli zirconi di un tufo', u='Ma'),
        variants=[dict(esclusione='iterativa'), dict(esclusione='iterativa', sistematica=0.1), dict(incertezza='esterna')],
        observe={'3': 'Nel grafico delle età ordinate le età più antiche formano una coda sopra la fascia della media, e la densità di tutte le analisi ha un secondo massimo attorno a 252 Ma; nel grafico degli scarti normalizzati alcuni zirconi superano di molto la fascia fra −2 e 2.'},
        interpretation=[
            'Con tutti gli zirconi la media pesata vale [[v0|Media pesata [Ma]]] Ma con MSWD [[v0|MSWD]], oltre il limite accettabile di [[v0|Limite superiore accettabile dell’MSWD]]: la dispersione analitica non spiega quella osservata, e la dispersione in eccesso vale [[v0|Dispersione in eccesso [Ma]]] Ma. La media sembra corretta perché gli zirconi più antichi e quelli più giovani si compensano in parte.',
            'L’esclusione iterativa elimina [[v1|Analisi escluse]] zirconi, tutti ereditati, e porta l’MSWD a [[v1|MSWD]], entro il limite di [[v1|Limite superiore accettabile dell’MSWD]]; la media pesata scende però a [[v1|Media pesata [Ma]]] Ma, e l’intervallo interno di ±[[v1|Semiampiezza al 95% [Ma]]] Ma esclude i 250,0 Ma del generatore. Restano infatti nel campione uno zircone ereditato più antico di 1,2 Ma e i due che hanno perso piombo: come osserva Vermeesch, la media pesata può essere fuorviante quando le età vere dei cristalli non coincidono, anche con un MSWD accettabile.',
            'Aggiungendo un’incertezza sistematica dello 0,1% la semiampiezza sale da [[v1|Semiampiezza al 95% [Ma]]] a [[v2|Semiampiezza al 95% [Ma]]] Ma e l’intervallo comprende di nuovo il valore del generatore. Con zirconi così precisi la scelta dei cristalli e la parte sistematica pesano più dell’errore analitico della media, che con trenta analisi diventa molto piccolo.',
        ],
        gen=dict(n=30, eta=250.0, rel=[0.12, 0.2], scarti=[1.2, 1.8, 2.5, 3.0, -1.0, -1.8], extra=0, prefisso='Z', cifre=3),
        columns=dict(COLS, analisi='identificativo dello zircone', eta='età U-Pb, milioni di anni (Ma)', sigma='errore standard analitico a 1σ, Ma'),
        dataset='Campione sintetico di 30 età U-Pb di singoli zirconi',
        processing=['Età vera 250,0 Ma; quattro zirconi spostati di 1,2, 1,8, 2,5 e 3,0 Ma verso età più antiche e due di 1,0 e 1,8 Ma verso età più giovani.',
                    'Errore standard relativo uniforme fra lo 0,12 e lo 0,2% dell’età vera; età normali con quella deviazione standard.',
                    'Valori arrotondati a 0,001 Ma e righe in ordine casuale.'],
        limits=['Nessuna discordanza fra sistemi di decadimento, nessun errore sistematico nei dati.'],
    ),
}
