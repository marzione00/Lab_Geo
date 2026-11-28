# M13 · Archivi sedimentari: modello età-profondità con simulazioni delle ancore, durate e confronto fra modelli.
CODE = r"""# {{archivio}}: le righe di tipo ancora portano profondità, età e deviazione standard delle datazioni,
# quelle di tipo campione profondità e valore del proxy. L'ancora esclusa è numerata dall'alto.
anc <- observations[observations$tipo == "ancora", ]
cmp <- observations[observations$tipo == "campione", ]
anc <- anc[order(anc$profondita), ]
usate <- if (p$esclusa > 0) anc[-p$esclusa, ] else anc
stopifnot(nrow(usate) >= 3, all(usate$sd_anni > 0), !anyNA(cmp$proxy))

# Modello età-profondità: interpolazione lineare fra le ancore, prolungata oltre le estreme con i segmenti
# terminali, oppure retta dei minimi quadrati pesati con 1/sd². Ogni simulazione estrae le età delle ancore
# dalle loro distribuzioni normali; con l'interpolazione si scartano le simulazioni con età non crescenti.
prolunga <- function(x, y, z) {
  out <- approx(x, y, z)$y
  k <- length(x)
  sopra <- z < x[1]
  sotto <- z > x[k]
  out[sopra] <- y[1] + (z[sopra] - x[1]) * (y[2] - y[1]) / (x[2] - x[1])
  out[sotto] <- y[k] + (z[sotto] - x[k]) * (y[k] - y[k - 1]) / (x[k] - x[k - 1])
  out
}
eta_a <- function(e, z) {
  if (p$modello == "interpolazione") return(prolunga(usate$profondita, e, z))
  b <- lm.wfit(cbind(1, usate$profondita), e, 1 / usate$sd_anni^2)$coefficients
  b[1] + b[2] * z
}
simulazioni <- 2000
k <- nrow(usate)
E <- matrix(rnorm(simulazioni * k, rep(usate$eta_anni, simulazioni), rep(usate$sd_anni, simulazioni)),
            simulazioni, k, byrow = TRUE)
if (p$modello == "interpolazione") E <- E[apply(E, 1, function(e) all(diff(e) > 0)), , drop = FALSE]
stopifnot(nrow(E) >= 50)
z <- c(p$profondita, {{d1}}, {{d2}}, usate$profondita, cmp$profondita)
A <- t(apply(E, 1, eta_a, z = z))

# Età della profondità scelta; durata dell'intervallo fra {{d1}} e {{d2}} {{up}} calcolata entro ogni
# simulazione oppure con estremi presi da simulazioni diverse; accordo delle ancore con il modello mediano.
q <- function(x) quantile(x, c(0.025, 0.5, 0.975), names = FALSE)
eta_p <- q(A[, 1])
durata <- A[, 3] - A[, 2]
indipendente <- A[, 3] - sample(A[, 2])
mediana <- apply(A, 2, median)
residui <- (mediana[3 + seq_len(k)] - usate$eta_anni) / usate$sd_anni
eta_c <- mediana[-(1:(3 + k))]
fuori <- p$profondita < min(usate$profondita) || p$profondita > max(usate$profondita)
metrics <- metric(
  "Ancore usate" = k,
  "Simulazioni accettate [%]" = f(100 * nrow(E) / simulazioni),
  "Età mediana alla profondità scelta [anni]" = round(eta_p[2]),
  "Limite inferiore al 95% [anni]" = round(eta_p[1]),
  "Limite superiore al 95% [anni]" = round(eta_p[3]),
  "Estrapolazione" = if (fuori) "sì" else "no",
  "Durata dell’intervallo [anni]" = round(median(durata)),
  "Ampiezza al 95% della durata [anni]" = round(diff(q(durata)[c(1, 3)])),
  "Ampiezza al 95% con estremi indipendenti [anni]" = round(diff(q(indipendente)[c(1, 3)])),
  "Tasso di accumulo nell’intervallo [{{up}} per secolo]" = f(100 * ({{d2}} - {{d1}}) / median(durata)),
  "Scarto normalizzato medio delle ancore" = f(sqrt(mean(residui^2))),
  "Passo temporale massimo fra campioni [anni]" = round(max(diff(eta_c))),
  "Passo temporale minimo fra campioni [anni]" = round(min(diff(eta_c)))
)
data <- data.frame(profondita = cmp$profondita, eta_mediana = round(eta_c), proxy = cmp$proxy)

# Modello età-profondità con la banda al 95% e le ancore; proxy sulla scala del tempo con l'intervallo
# fra {{d1}} e {{d2}} {{up}}; distribuzioni della durata con estremi della stessa simulazione e indipendenti.
fascia <- data.frame(prof = z[-(1:(3 + k))], basso = apply(A[, -(1:(3 + k))], 2, quantile, 0.025),
                     mediana = eta_c, alto = apply(A[, -(1:(3 + k))], 2, quantile, 0.975))
anc$stato <- ifelse(seq_len(nrow(anc)) == p$esclusa, "Esclusa", "Usata")
g1 <- ggplot(fascia, aes(prof)) +
  geom_ribbon(aes(ymin = basso, ymax = alto), fill = col_geo[1], alpha = 0.25) +
  geom_line(aes(y = mediana), colour = col_geo[1], linewidth = 1) +
  geom_pointrange(data = anc, aes(x = profondita, y = eta_anni, ymin = eta_anni - 2 * sd_anni,
                                  ymax = eta_anni + 2 * sd_anni, colour = stato), inherit.aes = FALSE) +
  geom_vline(xintercept = p$profondita, linetype = "dashed", colour = "grey45") +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2]), drop = FALSE) +
  scale_x_reverse() + coord_flip() +
  labs(title = "{{titolo1}}", subtitle = paste("Modello:", p$modello, "· banda al 95% · barre: ±2 sd"),
       x = "Profondità [{{up}}]", y = "Età [anni]")
lim <- median(A[, 2])
lim2 <- median(A[, 3])
g2 <- ggplot(data, aes(eta_mediana, proxy)) +
  annotate("rect", xmin = lim, xmax = lim2, ymin = -Inf, ymax = Inf, fill = col_geo[2], alpha = 0.15) +
  geom_line(colour = "grey60", linewidth = 0.4) + geom_point(colour = col_geo[1], size = 1.2) +
  labs(title = "{{titolo2}}",
       subtitle = "Età mediane dei campioni · area: intervallo fra {{d1}} e {{d2}} {{up}}",
       x = "Età [anni]", y = "{{proxy_lab}}")
durate <- data.frame(d = c(durata, indipendente),
                     modo = rep(c("Estremi della stessa simulazione", "Estremi indipendenti"),
                                each = length(durata)))
g3 <- ggplot(durate, aes(d, fill = modo)) + geom_density(alpha = 0.45, colour = NA) +
  scale_fill_manual(values = col_geo[1:2]) +
  labs(title = "Durata dell’intervallo", subtitle = "Fra {{d1}} e {{d2}} {{up}}", x = "Durata [anni]",
       y = "Densità")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M13',
    prerequisites=['M05', 'M13'],
    preparation='Interpolazione lineare, regressione pesata, simulazione di variabili normali, quantili.',
    formula=r'\begin{gathered}t(z)=t_i+(z-z_i)\,\dfrac{t_{i+1}-t_i}{z_{i+1}-z_i},\qquad z_i\le z\le z_{i+1}\\ t_i^{(s)}\sim\mathcal N\!\left(\hat t_i,\sigma_i^2\right),\qquad D^{(s)}=t^{(s)}(z_2)-t^{(s)}(z_1)\end{gathered}',
    formulaExplanation='Fra due ancore consecutive, alle profondità z_i e z_{i+1}, l’età cresce linearmente con la profondità. In ogni simulazione s le età delle ancore vengono estratte da distribuzioni normali centrate sulle età misurate t̂_i con deviazioni standard σ_i. La durata D fra le profondità z₁ e z₂ si calcola entro la stessa simulazione, per cui conserva la covarianza dovuta alle ancore comuni ai due estremi.',
    controls=[
        dict(key='modello', type='select', label='Modello età-profondità', value='interpolazione',
             options=[dict(value='interpolazione', label='Interpolazione lineare fra le ancore'),
                      dict(value='regressione', label='Retta dei minimi quadrati pesati')]),
        dict(key='esclusa', type='number', label='Ancora esclusa, numerata dall’alto (0: nessuna)', value=0, min=0, max=0, step=1),
        dict(key='profondita', type='number', label='Profondità di cui stimare l’età [{{up}}]', value=0, min=0, max=0, step=1),
    ],
    code=CODE,
    limitations=[
        'Il modello classico tratta come indipendenti le età delle ancore e ignora la regolarità dell’accumulo: le sue bande tendono a sottostimare l’incertezza, come mostrato dalle simulazioni di Blaauw e colleghi.',
        'Le età normali sostituiscono le distribuzioni calibrate delle datazioni al radiocarbonio, spesso asimmetriche e con più massimi.',
    ],
    sources=[
        dict(label='Blaauw 2010 · Methods and code for classical age-modelling of radiocarbon sequences', url='https://doi.org/10.1016/j.quageo.2010.01.002'),
        dict(label='Telford, Heegaard e Birks 2004 · All age-depth models are wrong: but how badly?', url='https://doi.org/10.1016/j.quascirev.2003.11.003'),
        dict(label='Blaauw e colleghi 2018 · Double the dates and go for Bayes', url='https://research-portal.st-andrews.ac.uk/en/publications/double-the-dates-and-go-for-bayes-impacts-of-model-choice-dating-/'),
    ],
    reading='Con [[Ancore usate]] ancore e il modello [[p.modello]] viene accettato il [[Simulazioni accettate [%]]]% delle simulazioni. A [[p.profondita]] {{up}} l’età mediana è [[Età mediana alla profondità scelta [anni]]] anni, con intervallo al 95% da [[Limite inferiore al 95% [anni]]] a [[Limite superiore al 95% [anni]]] anni; estrapolazione: [[Estrapolazione]]. L’intervallo fra {{d1}} e {{d2}} {{up}} dura [[Durata dell’intervallo [anni]]] anni, con ampiezza al 95% di [[Ampiezza al 95% della durata [anni]]] anni, contro [[Ampiezza al 95% con estremi indipendenti [anni]]] anni con estremi indipendenti. Lo scarto normalizzato medio delle ancore vale [[Scarto normalizzato medio delle ancore]].',
    variants=[],
    seed_help='Il seme determina le 2000 simulazioni delle età delle ancore.',
    guide=dict(
        introduction='Un archivio sedimentario registra il tempo nella profondità, ma soltanto alcuni livelli sono datati. La soluzione costruisce un modello età-profondità dalle ancore, propaga le loro incertezze con simulazioni, assegna un’età a ogni campione del proxy e stima la durata di un intervallo mantenendo la covarianza fra i suoi estremi.',
        hints=[
            'Se entrambi gli estremi di un intervallo cadono fra le stesse due ancore, gli errori delle loro età sono indipendenti?',
            'Che cosa indica una datazione più antica di quella di uno strato sottostante?',
            'Campioni equidistanti in profondità sono equidistanti nel tempo?',
        ],
        stages=[
            dict(title='Separare ancore e campioni', blocks=[0],
                 explanation='Il codice divide le righe in ancore e campioni, ordina le ancore per profondità, rimuove quella indicata dal controllo e verifica che restino almeno tre ancore con deviazioni standard positive.',
                 observe='Con i parametri iniziali il modello usa [[v0|Ancore usate]] ancore.'),
            dict(title='Costruire il modello e simulare le ancore', blocks=[1],
                 explanation='prolunga interpola linearmente e, oltre le ancore estreme, prosegue con i segmenti terminali. Con la regressione, lm.wfit stima la retta pesata con 1/sd². La matrice E contiene 2000 estrazioni delle età delle ancore; con l’interpolazione si conservano soltanto quelle con età crescenti. Per ogni simulazione eta_a calcola le età di tutte le profondità richieste.',
                 observe='Viene accettato il [[v0|Simulazioni accettate [%]]]% delle simulazioni.'),
            dict(title='Riassumere età, durate e accordo', blocks=[2],
                 explanation='I quantili delle simulazioni danno l’età mediana e l’intervallo al 95% della profondità scelta. La durata dell’intervallo si calcola come differenza delle età entro la stessa simulazione; rimescolando con sample le età dell’estremo superiore si ottiene la durata con estremi indipendenti. Lo scarto normalizzato misura in deviazioni standard la distanza fra le ancore e il modello mediano.',
                 observe='L’intervallo fra {{d1}} e {{d2}} {{up}} dura [[v0|Durata dell’intervallo [anni]]] anni.'),
            dict(title='Rappresentare modello, proxy e durate', blocks=[3],
                 explanation='Il primo grafico riporta la banda al 95% del modello, la curva mediana e le ancore con barre di due deviazioni standard, con la profondità verso il basso. Il secondo riporta il proxy sulle età mediane dei campioni e l’intervallo studiato. Il terzo confronta le distribuzioni della durata nei due modi di propagare l’incertezza.',
                 observe='La distribuzione con estremi indipendenti è più larga di quella calcolata entro la stessa simulazione.'),
        ],
        interpretation=[],
        alternatives=[
            'I modelli bayesiani, come rbacon e Bchron, impongono che l’età cresca con la profondità e descrivono l’accumulo come un processo con memoria.',
            'Una spline di lisciamento attraversa le ancore con pendenza continua e richiede la scelta del grado di lisciamento.',
            'Le datazioni al radiocarbonio si calibrano con le curve IntCal prima di costruire il modello, per esempio con il pacchetto rintcal.',
        ],
        pitfalls=[
            'Combinare le incertezze dei due estremi di una durata come se fossero indipendenti ignora la covarianza dovuta alle ancore comuni.',
            'Una retta unica attribuisce un tasso di accumulo costante anche dove l’archivio cresce a velocità diverse.',
            'Prolungare il modello oltre l’ancora più profonda presuppone che il tasso dell’ultimo segmento resti invariato.',
        ],
    ),
)

BASE = dict(archivio='Carota', titolo1='Modello età-profondità', titolo2='Proxy sulla scala del tempo')
COLS = dict(tipo='ancora oppure campione', codice='identificativo', profondita='profondità', eta_anni='età della datazione, anni prima del presente',
            sd_anni='deviazione standard della datazione, anni', proxy='valore del proxy')

WORLDS = {
    'M13-b': dict(
        planet='Chronos b', family='gaia', seed=13021,
        title='La durata di un episodio secco nel lago di Chronos b',
        question='Quanto è durato l’episodio secco registrato dal polline arboreo nei sedimenti del lago di Chronos b, e con quale incertezza?',
        narrative=[
            'Una carota di 6,4 m prelevata al centro di un lago di Chronos b registra la vegetazione del bacino negli ultimi diecimila anni. Fra 458 e 474 cm la percentuale di polline arboreo scende bruscamente e poi risale: un episodio secco ha ridotto la copertura forestale.',
            'Il campione sintetico contiene 8 datazioni con deviazioni standard da 40 a 120 anni e 160 campioni di polline, uno ogni 4 cm. Nel generatore l’accumulo varia lungo la carota da circa 4 a circa 9 cm per secolo, e l’episodio secco dura 400 anni.',
            'M. Blaauw ha descritto il modello età-profondità classico: si estraggono più volte le età delle datazioni dalle loro distribuzioni, si traccia ogni volta una curva fra di esse e si scartano le curve con inversioni. R. J. Telford e colleghi hanno mostrato che con poche datazioni nessun modello riproduce in modo affidabile la cronologia vera, e che gli intervalli calcolati risultano ottimistici. L’indagine stima la durata dell’episodio e confronta due modi di propagarne l’incertezza.',
        ],
        steps=[
            'Stima l’età della base dell’episodio, a 474 cm.',
            'Confronta l’ampiezza al 95% della durata calcolata nella stessa simulazione e con estremi indipendenti.',
            'Ripeti la stima con la retta pesata e confronta durata e scarto normalizzato.',
        ],
        limitations=['Campione sintetico: le età sono normali e prive di calibrazione, e il tasso di accumulo cambia soltanto ai nodi della curva vera.'],
        sources=[],
        names=dict(BASE, up='cm', d1='458', d2='474', proxy_lab='Polline arboreo [%]'),
        control_values=dict(esclusa=dict(max=8), profondita=dict(value=474, min=0, max=640, step=2)),
        variants=[dict(modello='regressione'), dict(esclusa=6)],
        observe={'3': 'Le ancore seguono da vicino la curva mediana, con una pendenza che cambia attorno a 420 cm; il polline arboreo scende di circa 15 punti per alcuni secoli, e la durata calcolata nella stessa simulazione ha una distribuzione stretta.'},
        interpretation=[
            'Con l’interpolazione la base dell’episodio ha età mediana di [[v0|Età mediana alla profondità scelta [anni]]] anni, fra [[v0|Limite inferiore al 95% [anni]]] e [[v0|Limite superiore al 95% [anni]]] anni. L’episodio dura [[v0|Durata dell’intervallo [anni]]] anni, vicino ai 400 del generatore; calcolata nella stessa simulazione, la durata ha un intervallo al 95% ampio [[v0|Ampiezza al 95% della durata [anni]]] anni, mentre combinando estremi presi da simulazioni diverse l’ampiezza sale a [[v0|Ampiezza al 95% con estremi indipendenti [anni]]] anni. I due estremi cadono fra le ancore a 440 e 540 cm e ne condividono gli errori, per cui la loro differenza è molto più precisa delle due età.',
            'La retta pesata riduce la durata a [[v1|Durata dell’intervallo [anni]]] anni, perché attribuisce all’intervallo il tasso medio della carota, più alto di quello del tratto profondo, e il suo scarto normalizzato medio, [[v1|Scarto normalizzato medio delle ancore]], indica ancore distanti dalla retta di molte deviazioni standard. Escludendo l’ancora a 440 cm la durata diventa [[v2|Durata dell’intervallo [anni]]] anni, con ampiezza al 95% di [[v2|Ampiezza al 95% della durata [anni]]] anni.',
        ],
        gen=dict(prefisso='L', nodi_prof=[0, 150, 300, 420, 520, 640], nodi_eta=[0, 1800, 3500, 5200, 7600, 10500],
                 ancore_prof=[40, 120, 210, 300, 380, 440, 540, 610], ancore_sd=[40, 50, 60, 60, 70, 80, 100, 120], passo=4,
                 livello=70, ampiezza=3, periodo=1500, evento=[6100, 6500], salto=-15, rumore=2.5, cifre=1, arrotonda=10),
        columns=dict(COLS, profondita='profondità, cm', proxy='polline arboreo, percentuale del totale'),
        dataset='Carota lacustre sintetica con 8 datazioni e 160 campioni di polline',
        processing=['Curva vera lineare a tratti fra i nodi (0, 150, 300, 420, 520, 640 cm) e (0, 1800, 3500, 5200, 7600, 10500 anni).',
                    'Età delle ancore = età vera + errore normale con la deviazione standard dichiarata, arrotondata a 10 anni.',
                    'Polline arboreo = 70% + oscillazione di 3 punti con periodo 1500 anni − 15 punti fra 6100 e 6500 anni + rumore di 2,5 punti.'],
        limits=['Nessuna calibrazione, nessuna datazione anomala.'],
    ),
    'M13-c': dict(
        planet='Chronos c', family='temperate', seed=13031,
        title='Una datazione fuori sequenza nella torbiera di Chronos c',
        question='Come cambia la cronologia della torbiera di Chronos c quando una datazione risulta più antica di quella dello strato sottostante?',
        narrative=[
            'Nelle torbiere alte di Chronos c il grado di umificazione registra l’umidità della superficie: H. Biester e colleghi ricordano che la decomposizione della torba è un indicatore usato di frequente per ricostruire idrologia e clima del passato. Una carota di 4 m è datata con sei campioni di torba in massa, e il proxy è misurato ogni 2 cm.',
            'Nel generatore la datazione a 230 cm proviene in parte da materiale più antico rimaneggiato e risulta più vecchia di circa 900 anni, tanto da superare l’età dell’ancora a 290 cm. T. E. Törnqvist e colleghi hanno documentato che i campioni organici in massa possono risultare troppo antichi per la presenza di detriti rimaneggiati, e che la datazione di macrofossili vegetali riduce questi errori.',
            'L’interpolazione scarta le simulazioni in cui l’età non cresce con la profondità. L’indagine misura quante simulazioni sopravvivono, come cambiano età e durate nella parte invertita e che cosa accade escludendo la datazione anomala.',
        ],
        steps=[
            'Leggi la quota di simulazioni accettate e la durata dell’intervallo fra 240 e 260 cm.',
            'Escludi la quarta ancora e confronta età, durata e scarto normalizzato.',
            'Confronta la retta pesata con e senza la quarta ancora.',
        ],
        limitations=['Campione sintetico: la datazione anomala è una sola e il suo scarto è noto, mentre nelle carote reali più datazioni possono essere spostate in misura diversa.'],
        sources=[
            dict(label='Biester e colleghi 2014 · Metodi per il grado di decomposizione della torba, Biogeosciences 11', url='https://doi.org/10.5194/bg-11-2691-2014'),
            dict(label='Törnqvist e colleghi 1992 · Datazione di depositi organici con macrofossili, Radiocarbon 34', url='https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8113EB172B9106E7092AEFDBCEE3E4DD/S0033822200063840a.pdf/accurate-dating-of-organic-deposits-by-ams-14c-measurement-of-macrofossils.pdf'),
        ],
        names=dict(BASE, up='cm', d1='240', d2='260', proxy_lab='Umificazione [%]'),
        control_values=dict(esclusa=dict(max=6), profondita=dict(value=250, min=0, max=400, step=2)),
        variants=[dict(esclusa=4), dict(modello='regressione'), dict(modello='regressione', esclusa=4)],
        observe={'3': 'Nel modello età-profondità le ancore a 230 e 290 cm hanno età quasi uguali, e nel grafico del proxy i campioni fra le due profondità si addensano in una colonna verticale. La durata con estremi indipendenti comprende valori negativi.'},
        interpretation=[
            'Con tutte le ancore l’interpolazione accetta il [[v0|Simulazioni accettate [%]]]% delle simulazioni: quelle che sopravvivono hanno età quasi uguali a 230 e 290 cm, e i campioni fra le due profondità vengono compressi in pochi decenni. L’intervallo fra 240 e 260 cm dura [[v0|Durata dell’intervallo [anni]]] anni, con un tasso di accumulo di [[v0|Tasso di accumulo nell’intervallo [cm per secolo]]] cm per secolo, molte volte quello del resto della carota. Escludendo la quarta ancora le simulazioni accettate salgono al [[v1|Simulazioni accettate [%]]]%, la durata diventa [[v1|Durata dell’intervallo [anni]]] anni, vicina ai 300 del generatore, e l’età a 250 cm passa da [[v0|Età mediana alla profondità scelta [anni]]] a [[v1|Età mediana alla profondità scelta [anni]]] anni.',
            'La retta pesata assorbe l’anomalia senza scartare simulazioni, e il suo scarto normalizzato medio, [[v2|Scarto normalizzato medio delle ancore]] con tutte le ancore e [[v3|Scarto normalizzato medio delle ancore]] senza la quarta, segnala comunque un disaccordo fra ancore e modello. L’esclusione di una datazione richiede una ragione indipendente, come il tipo di materiale datato, e va dichiarata insieme alla cronologia.',
        ],
        gen=dict(prefisso='T', nodi_prof=[0, 100, 200, 300, 400], nodi_eta=[0, 900, 2100, 3600, 5600],
                 ancore_prof=[50, 110, 170, 230, 290, 350], ancore_sd=[50, 50, 50, 50, 50, 50], anomala=4, scarto=900, passo=2,
                 livello=40, ampiezza=5, periodo=800, evento=[2700, 3000], salto=-12, rumore=2, cifre=1, arrotonda=10),
        columns=dict(COLS, profondita='profondità, cm', proxy='umificazione della torba, percentuale'),
        dataset='Carota di torba sintetica con 6 datazioni, una anomala, e 200 campioni di umificazione',
        processing=['Curva vera lineare a tratti fra i nodi (0, 100, 200, 300, 400 cm) e (0, 900, 2100, 3600, 5600 anni).',
                    'Età delle ancore = età vera + errore normale di 50 anni; la quarta ancora, a 230 cm, riceve 900 anni in più.',
                    'Umificazione = 40% + oscillazione di 5 punti con periodo 800 anni − 12 punti fra 2700 e 3000 anni + rumore di 2 punti.'],
        limits=['Una sola datazione anomala; nessuna calibrazione.'],
    ),
    'M13-e': dict(
        planet='Chronos e', family='forest', seed=13051,
        title='Crescita irregolare di una stalagmite della foresta di Chronos e',
        question='Campioni prelevati ogni millimetro lungo una stalagmite di Chronos e corrispondono a intervalli di tempo uguali, e quanto è durata la fase umida registrata dal δ18O?',
        narrative=[
            'In una grotta sotto la foresta di Chronos e una stalagmite è cresciuta per circa settemila anni. La velocità di crescita dipende dall’acqua di stillicidio: J. Musgrove e colleghi hanno trovato in stalagmiti del Texas centrale velocità di crescita variabili di oltre due ordini di grandezza, con fasi rapide in corrispondenza di periodi più umidi.',
            'Il campione sintetico contiene 7 datazioni uranio-torio con incertezze di circa l’1%, più la sommità, ancora attiva al prelievo, inserita come ancora con età prossima a zero e incertezza di 5 anni, e 300 misure di δ18O, una per millimetro. Nel generatore la stalagmite cresce di 0,1 mm all’anno, tranne due fasi lente da 0,012 a 0,015 mm all’anno, fra 60 e 90 mm e fra 200 e 230 mm di profondità; una fase umida abbassa il δ18O di 0,8 per mille fra 3000 e 3400 anni.',
            'Un campionamento regolare in profondità diventa irregolare nel tempo: nei tratti lenti un millimetro raccoglie decenni. L’indagine ricostruisce le età dei campioni e la durata della fase umida, e valuta l’effetto di un cambiamento di velocità che cade fra due datazioni.',
        ],
        steps=[
            'Leggi il passo temporale minimo e massimo fra campioni consecutivi.',
            'Stima la durata della fase umida fra 130 e 170 mm e confrontala con i 400 anni del generatore.',
            'Confronta interpolazione e retta pesata attraverso lo scarto normalizzato.',
        ],
        limitations=['Campione sintetico: la crescita cambia bruscamente ai nodi e prosegue senza interruzioni, mentre le stalagmiti reali possono avere lacune di crescita invisibili a occhio.'],
        sources=[dict(label='Musgrove e colleghi 2001 · Geocronologia di speleotemi del Texas centrale, GSA Bulletin 113', url='https://www.jsg.utexas.edu/banner/files/Geochronology-of-Late-Pleistocene-GSA-2001.pdf')],
        names=dict(BASE, archivio='Stalagmite', up='mm', d1='130', d2='170', proxy_lab='δ18O [‰]'),
        control_values=dict(esclusa=dict(max=8), profondita=dict(value=215, min=0, max=300, step=1)),
        variants=[dict(modello='regressione')],
        observe={'3': 'Il modello età-profondità cambia pendenza fra le ancore; nel grafico del δ18O i punti sono fitti nei tratti di crescita rapida e radi in quelli lenti, e la fase umida appare come un abbassamento di circa 0,8 per mille.'},
        interpretation=[
            'Con l’interpolazione i campioni distano nel tempo da [[v0|Passo temporale minimo fra campioni [anni]]] a [[v0|Passo temporale massimo fra campioni [anni]]] anni: lo stesso millimetro rappresenta intervalli molto diversi, e una media su un numero fisso di campioni copre durate diverse lungo la stalagmite. La fase umida, fra 130 e 170 mm, dura [[v0|Durata dell’intervallo [anni]]] anni secondo il modello, contro i 400 del generatore: la base della fase cade fra le datazioni a 160 e 215 mm, e il rallentamento che inizia a 200 mm viene distribuito dall’interpolazione su tutto il segmento, attribuendo a 170 mm un’età troppo antica.',
            'L’intervallo al 95% della durata, ampio [[v0|Ampiezza al 95% della durata [anni]]] anni, descrive soltanto gli errori delle datazioni e ignora questo errore di modello. La retta pesata, con un tasso unico, porta la durata a [[v1|Durata dell’intervallo [anni]]] anni e lo scarto normalizzato medio a [[v1|Scarto normalizzato medio delle ancore]], contro [[v0|Scarto normalizzato medio delle ancore]] dell’interpolazione: una stalagmite con fasi di crescita diverse richiede datazioni più fitte dove la velocità cambia.',
        ],
        gen=dict(prefisso='U', nodi_prof=[0, 60, 90, 200, 230, 300], nodi_eta=[0, 600, 2600, 3700, 6200, 6900],
                 ancore_prof=[0, 20, 75, 110, 160, 215, 260, 290], ancore_sd=[5, 10, 15, 30, 35, 50, 65, 70], passo=1,
                 livello=-6, ampiezza=0.4, periodo=900, evento=[3000, 3400], salto=-0.8, rumore=0.15, cifre=2, arrotonda=1),
        columns=dict(COLS, profondita='distanza dalla sommità lungo l’asse di crescita, mm', proxy='δ18O della calcite, per mille'),
        dataset='Stalagmite sintetica con 7 datazioni uranio-torio, la sommità attiva e 300 misure di δ18O',
        processing=['Curva vera lineare a tratti fra i nodi (0, 60, 90, 200, 230, 300 mm) e (0, 600, 2600, 3700, 6200, 6900 anni).',
                    'Età delle ancore = età vera + errore normale con la deviazione standard dichiarata; la sommità, a 0 mm, ha deviazione standard di 5 anni.',
                    'δ18O = −6 + oscillazione di 0,4 con periodo 900 anni − 0,8 fra 3000 e 3400 anni + rumore di 0,15.'],
        limits=['Nessuna lacuna di crescita, nessuna contaminazione da torio detritico.'],
    ),
    'M13-f': dict(
        planet='Chronos f', family='plains', seed=13061,
        title='L’età della base di una sequenza di loess di Chronos f',
        question='Quanto è antica la base della sequenza di loess di Chronos f, un metro sotto la datazione più profonda, e quanto dipende la risposta dal modello età-profondità?',
        narrative=[
            'Le pianure di Chronos f sono coperte da loess, polveri trasportate dal vento e accumulate per decine di millenni, interrotte da paleosuoli formati nei periodi di deposizione lenta. Una parete di 12 m è datata con sei età di luminescenza otticamente stimolata, con incertezze di circa l’8%.',
            'T. Stevens e colleghi, con datazioni di luminescenza ravvicinate nel Plateau del Loess cinese, hanno mostrato che la sedimentazione è episodica, con tassi che variano rapidamente e discontinuità frequenti. Nel generatore il loess si accumula a 2-3 cm per secolo, mentre il paleosuolo fra 700 e 900 cm cresce di meno di 1 cm per secolo.',
            'La base della sezione, a 1150 cm, si trova sotto l’ultima datazione, a 1050 cm: la sua età richiede un’estrapolazione. L’indagine confronta la stima dell’interpolazione, prolungata con l’ultimo segmento, con quella della retta pesata, e la durata del paleosuolo nei due modelli.',
        ],
        steps=[
            'Stima l’età a 1150 cm con l’interpolazione e con la retta pesata.',
            'Confronta la durata del paleosuolo fra 720 e 880 cm nei due modelli.',
            'Valuta lo scarto normalizzato medio della retta.',
        ],
        limitations=['Campione sintetico: la sezione è continua, mentre le sequenze di loess reali possono contenere erosioni e lacune non visibili sul terreno.'],
        sources=[dict(label='Stevens e colleghi 2006 · Sedimentazione e diagenesi del loess cinese, Geology 34', url='https://pure.royalholloway.ac.uk/en/publications/sedimentation-and-diagenesis-of-chinese-loess-implications-for-th/')],
        names=dict(BASE, archivio='Sezione', up='cm', d1='720', d2='880', proxy_lab='Suscettività magnetica [10⁻⁸ m³/kg]'),
        control_values=dict(esclusa=dict(max=6), profondita=dict(value=1150, min=0, max=1200, step=10)),
        variants=[dict(modello='regressione')],
        observe={'3': 'Sotto l’ultima ancora la banda del modello si allarga rapidamente; la suscettività magnetica sale nel paleosuolo, e le durate del paleosuolo hanno distribuzioni ampie in entrambi i modi di calcolo.'},
        interpretation=[
            'Prolungando l’ultimo segmento, l’interpolazione attribuisce alla base un’età mediana di [[v0|Età mediana alla profondità scelta [anni]]] anni, con intervallo da [[v0|Limite inferiore al 95% [anni]]] a [[v0|Limite superiore al 95% [anni]]] anni; il generatore assegna a 1150 cm 67 500 anni. La retta pesata stima [[v1|Età mediana alla profondità scelta [anni]]] anni con un intervallo più stretto, da [[v1|Limite inferiore al 95% [anni]]] a [[v1|Limite superiore al 95% [anni]]] anni, che esclude il valore del generatore: la retta impone un tasso medio a tutta la sezione, e il suo scarto normalizzato medio vale [[v1|Scarto normalizzato medio delle ancore]].',
            'Il paleosuolo fra 720 e 880 cm dura [[v0|Durata dell’intervallo [anni]]] anni con l’interpolazione e [[v1|Durata dell’intervallo [anni]]] anni con la retta, contro i circa 21 600 anni del generatore: con datazioni distanti 170 e 230 cm, nessuno dei due modelli confina il rallentamento entro il paleosuolo. Una sedimentazione episodica richiede datazioni fitte proprio dove il tasso cambia.',
        ],
        gen=dict(prefisso='O', nodi_prof=[0, 200, 700, 900, 1200], nodi_eta=[0, 11000, 28000, 55000, 70000],
                 ancore_prof=[80, 260, 480, 650, 820, 1050], ancore_sd=[350, 1100, 1700, 2200, 3500, 5000], passo=10,
                 livello=60, ampiezza=10, periodo=20000, evento=[28000, 55000], salto=80, rumore=8, cifre=0, arrotonda=100),
        columns=dict(COLS, profondita='profondità dalla superficie, cm', proxy='suscettività magnetica, 10⁻⁸ m³/kg'),
        dataset='Sezione di loess sintetica con 6 datazioni di luminescenza e 120 misure di suscettività',
        processing=['Curva vera lineare a tratti fra i nodi (0, 200, 700, 900, 1200 cm) e (0, 11 000, 28 000, 55 000, 70 000 anni).',
                    'Età delle ancore = età vera + errore normale con la deviazione standard dichiarata, arrotondata a 100 anni.',
                    'Suscettività = 60 + oscillazione di 10 con periodo 20 000 anni + 80 nel paleosuolo, fra 28 000 e 55 000 anni, + rumore di 8.'],
        limits=['Nessuna erosione, nessuna lacuna, nessuna miscelazione per bioturbazione.'],
    ),
}
