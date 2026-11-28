# M06 · Test di ipotesi: test t di Welch, test dei ranghi e permutazioni, effetto e potenza.
CODE = r"""# Misure di {{yname}} in due gruppi, {{gA}} e {{gB}}; {{disegno_testo}}.
appaiato <- {{appaiato}}
d <- observations[order(observations${{chiave}}), ]
A_tutte <- d${{y}}[d${{g}} == "{{gA}}"]
B_tutte <- d${{y}}[d${{g}} == "{{gB}}"]
n <- min(p$n, length(A_tutte), length(B_tutte))
A <- A_tutte[seq_len(n)]
B <- B_tutte[seq_len(n)]
stopifnot(n >= 5)
direzione <- if (p$alternativa == "bilaterale") "two.sided" else "{{direzione}}"
diff_oss <- mean(B) - mean(A)

# Test scelto sulla differenza {{gB}} meno {{gA}}. La distribuzione di permutazione scambia a caso le
# etichette dei gruppi, oppure il segno delle differenze nelle coppie, e serve sia al test di
# permutazione sia al grafico della distribuzione sotto l'ipotesi nulla.
nulla <- replicate(2000, if (appaiato) mean((B - A) * sample(c(-1, 1), n, replace = TRUE)) else {
  z <- sample(c(A, B))
  mean(z[seq_len(n)]) - mean(z[-seq_len(n)])
})
p_perm <- switch(direzione,
  two.sided = (sum(abs(nulla) >= abs(diff_oss)) + 1) / 2001,
  greater = (sum(nulla >= diff_oss) + 1) / 2001,
  less = (sum(nulla <= diff_oss) + 1) / 2001)
risultato <- switch(p$test,
  welch = { t <- t.test(B, A, paired = appaiato, alternative = direzione); c(unname(t$statistic), t$p.value) },
  wilcoxon = { w <- wilcox.test(B, A, paired = appaiato, alternative = direzione, exact = FALSE); c(unname(w$statistic), w$p.value) },
  permutazione = c(diff_oss, p_perm))
ic <- t.test(B, A, paired = appaiato)$conf.int
effetto <- if (appaiato) mean(B - A) / sd(B - A) else diff_oss / sqrt((var(A) + var(B)) / 2)

# Potenza: 300 nuovi campioni di n misure per gruppo, estratti con reinserimento da tutte le misure
# disponibili, e quota di quelli in cui il test t rifiuta l'ipotesi nulla al livello 0,05.
rifiuti <- replicate(300, {
  i <- sample(length(A_tutte), n, replace = TRUE)
  j <- if (appaiato) i else sample(length(B_tutte), n, replace = TRUE)
  t.test(B_tutte[j], A_tutte[i], paired = appaiato, alternative = direzione)$p.value < 0.05
})
metrics <- metric(
  "{{nnome}}" = n,
  "Media {{gA}} [{{unit}}]" = f(mean(A), 4),
  "Media {{gB}} [{{unit}}]" = f(mean(B), 4),
  "Differenza delle medie [{{unit}}]" = f(diff_oss, 3),
  "Intervallo al 95%, limite inferiore [{{unit}}]" = f(ic[1], 3),
  "Intervallo al 95%, limite superiore [{{unit}}]" = f(ic[2], 3),
  "Statistica del test" = f(risultato[1], 4),
  "Valore p" = format(risultato[2], digits = 3),
  "Dimensione dell’effetto" = f(effetto, 3),
  "Potenza stimata del test t" = f(mean(rifiuti), 3)
)
data <- data.frame(indice = seq_len(n), A = A, B = B)
names(data)[2:3] <- c("{{gA}}", "{{gB}}")

# Misure dei due gruppi, con le coppie unite da segmenti nel disegno appaiato, e distribuzione
# della differenza delle medie sotto l'ipotesi nulla, con il valore osservato.
lungo <- data.frame(gruppo = factor(rep(c("{{gA}}", "{{gB}}"), each = n), levels = c("{{gA}}", "{{gB}}")),
                    valore = c(A, B), coppia = rep(seq_len(n), 2))
g1 <- ggplot(lungo, aes(x = gruppo, y = valore)) +
  geom_boxplot(fill = col_geo[1], alpha = 0.25, outlier.shape = NA, width = 0.5)
if (appaiato) g1 <- g1 + geom_line(aes(group = coppia), colour = "grey60", alpha = 0.6)
g1 <- g1 + geom_point(aes(colour = gruppo), size = 2, alpha = 0.8,
                      position = if (appaiato) "identity" else position_jitter(width = 0.08, height = 0)) +
  scale_colour_manual(values = col_geo[c(2, 3)], guide = "none") +
  labs(title = "{{titolo1}}", subtitle = paste(n, if (appaiato) "coppie" else "misure per gruppo", "· test", p$test),
       x = NULL, y = "{{ylab}}")
g2 <- ggplot(data.frame(x = nulla), aes(x = x)) +
  geom_histogram(bins = 40, fill = col_geo[1], alpha = 0.7) +
  geom_vline(xintercept = diff_oss, colour = col_geo[2], linewidth = 1.2) +
  labs(title = "Distribuzione di permutazione", subtitle = "Differenza delle medie sotto l’ipotesi nulla; linea: valore osservato",
       x = "Differenza {{gB}} meno {{gA}} [{{unit}}]", y = "Permutazioni")
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M06',
    prerequisites=['M05', 'M06'],
    preparation='Ipotesi nulla e alternativa, valore p, intervallo di confidenza di una differenza, idea di potenza.',
    formula=r'\begin{gathered}t=\frac{\bar x_B-\bar x_A}{\sqrt{s_A^2/n_A+s_B^2/n_B}}\\ p_{\mathrm{perm}}=\frac{1+\#\{|\Delta^{*}|\ge|\Delta_{\mathrm{oss}}|\}}{1+N_{\mathrm{perm}}}\end{gathered}',
    formulaExplanation='t è la statistica di Welch per due gruppi indipendenti, con varianze s² stimate separatamente; nel disegno appaiato il test usa le differenze entro le coppie. Il valore p di permutazione conta le differenze Δ* ottenute rimescolando le etichette, o i segni delle differenze appaiate, almeno estreme quanto quella osservata; l’unità aggiunta a numeratore e denominatore evita un valore p nullo.',
    controls=[
        dict(key='test', type='select', label='Test', value='welch',
             options=[dict(value='welch', label='t di Welch o t appaiato'), dict(value='wilcoxon', label='Ranghi di Wilcoxon'), dict(value='permutazione', label='Permutazione della differenza delle medie')]),
        dict(key='alternativa', type='select', label='Ipotesi alternativa', value='bilaterale',
             options=[dict(value='bilaterale', label='Bilaterale'), dict(value='direzionale', label='{{direzione_testo}}')]),
        dict(key='n', type='number', label='{{nnome}}', value=0, min=5, max=0, step=1),
    ],
    seed_help='Il seme determina le permutazioni e i campioni della stima della potenza.',
    code=CODE,
    limitations=['La potenza è stimata ricampionando tutte le misure disponibili: descrive esperimenti con effetti e dispersioni simili a quelli già misurati.'],
    sources=[
        dict(label='R · documentazione di t.test', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/t.test.html'),
        dict(label='R · documentazione di wilcox.test', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/wilcox.test.html'),
    ],
    reading='Con [[{{nnome}}]] {{nunita}} e il test [[p.test]] ad alternativa [[p.alternativa]], la media è [[Media {{gA}} [{{unit}}]]] {{unit}} per {{gA}} e [[Media {{gB}} [{{unit}}]]] {{unit}} per {{gB}}: differenza [[Differenza delle medie [{{unit}}]]] {{unit}}, con intervallo al 95% da [[Intervallo al 95%, limite inferiore [{{unit}}]]] a [[Intervallo al 95%, limite superiore [{{unit}}]]] {{unit}}. La statistica vale [[Statistica del test]] e il valore p [[Valore p]]; la dimensione dell’effetto è [[Dimensione dell’effetto]] e la potenza stimata del test t [[Potenza stimata del test t]].',
    guide=dict(
        introduction='Un test di ipotesi valuta se una differenza osservata è compatibile con la sola variabilità casuale. La soluzione confronta due gruppi con tre test, li affianca all’intervallo di confidenza e alla dimensione dell’effetto e stima la potenza, cioè la probabilità di riconoscere una differenza di quella entità con il numero di misure scelto.',
        hints=[
            'Nel disegno appaiato le misure dello stesso sito non sono indipendenti: quale grandezza va analizzata per ogni sito?',
            'Che cosa rappresenta una singola permutazione delle etichette, e quale ipotesi rende lecito scambiarle?',
            'Un valore p alto con poche misure significa che i gruppi sono uguali?',
        ],
        stages=[
            dict(title='Preparare i due gruppi', blocks=[0],
                 explanation='Il codice ordina le osservazioni per {{chiave}}, separa i due gruppi e conserva le prime n misure di ciascuno, oppure le prime n coppie nel disegno appaiato. La direzione dell’alternativa è espressa sulla differenza {{gB}} meno {{gA}}.',
                 observe='Con i parametri iniziali le misure sono [[v0|{{nnome}}]] per gruppo, con medie [[v0|Media {{gA}} [{{unit}}]]] e [[v0|Media {{gB}} [{{unit}}]]] {{unit}}.'),
            dict(title='Eseguire il test', blocks=[1],
                 explanation='replicate costruisce 2000 differenze sotto l’ipotesi nulla, scambiando le etichette dei gruppi o il segno delle differenze appaiate. switch esegue il test scelto: t di Welch o t appaiato, test dei ranghi di Wilcoxon, oppure il test di permutazione. L’intervallo di confidenza al 95% della differenza e la dimensione dell’effetto, differenza divisa per una deviazione standard, completano il risultato.',
                 observe='Con il test t la statistica vale [[v0|Statistica del test]] e il valore p [[v0|Valore p]]; la differenza è [[v0|Differenza delle medie [{{unit}}]]] {{unit}}, con intervallo da [[v0|Intervallo al 95%, limite inferiore [{{unit}}]]] a [[v0|Intervallo al 95%, limite superiore [{{unit}}]]] {{unit}}.'),
            dict(title='Stimare la potenza', blocks=[2],
                 explanation='Il codice tratta l’insieme di tutte le misure come popolazione, ne estrae 300 nuovi campioni con n misure per gruppo e conta in quanti il test t rifiuta l’ipotesi nulla al livello 0,05. La quota stima la probabilità di riconoscere la differenza presente nell’insieme completo con il numero di misure scelto.',
                 observe='La potenza stimata del test t vale [[v0|Potenza stimata del test t]].'),
            dict(title='Rappresentare gruppi e distribuzione nulla', blocks=[3],
                 explanation='Il primo grafico mostra le misure dei due gruppi con i diagrammi a scatola, e nel disegno appaiato unisce con un segmento le misure dello stesso sito. Il secondo riporta la distribuzione di permutazione con la differenza osservata.',
                 observe=''),
        ],
        interpretation=[],
        alternatives=[
            'Un intervallo bootstrap della differenza delle medie descrive l’incertezza senza ipotesi sulla forma delle distribuzioni.',
            'Quando i due gruppi hanno dispersioni molto diverse, il confronto delle mediane con lo stimatore di Hodges-Lehmann è un’alternativa robusta alla differenza delle medie.',
        ],
        pitfalls=[
            'Scegliere l’alternativa direzionale dopo aver visto i dati dimezza indebitamente il valore p: la direzione va fissata prima dell’analisi.',
            'Un valore p elevato con poche misure indica una potenza bassa e lascia aperta la presenza di una differenza.',
            'Analizzare come indipendenti misure appaiate ignora la variabilità comune ai due metodi nello stesso sito e riduce la potenza del test.',
        ],
    ),
)

WORLDS = {
    'M06-e': dict(
        planet='Dione e', family='arctic', seed=6065,
        title='Spessore del ghiaccio marino di Dione e: trivella e induzione elettromagnetica',
        question='Lo strumento a induzione elettromagnetica sottostima lo spessore del ghiaccio di Dione e rispetto ai fori di trivella, e di quanto?',
        narrative=[
            'Lo spessore del ghiaccio marino si misura direttamente con fori di trivella, oppure da remoto con sonde a induzione elettromagnetica, che rilevano la distanza dall’acqua di mare conduttiva sotto il ghiaccio. Sul ghiaccio pianeggiante dell’Artico le sonde portatili hanno dato spessori entro il 5–10% di quelli dei fori; sulle creste di pressione la loro impronta ampia ne smussa lo spessore.',
            'Su Dione e i due metodi hanno misurato lo stesso punto in 40 siti. Nel generatore la sonda legge in media il 97% dello spessore vero; nei siti su creste di pressione, uno su cinque, legge il 78%.',
            'Le due misure dello stesso sito condividono lo spessore vero: il confronto riguarda la differenza entro ciascun sito. L’indagine verifica se la sonda sottostima lo spessore e misura la sottostima con il suo intervallo.',
        ],
        steps=[
            'Confronta i due metodi con 20 siti e il test t appaiato, con l’alternativa bilaterale e con quella direzionale.',
            'Ripeti il confronto con il test dei ranghi e con le permutazioni dei segni.',
            'Osserva nel grafico i siti con le differenze maggiori e stima la potenza con 10 e con 40 siti.',
        ],
        limitations=['Dati sintetici: errore di misura costante per la trivella e per la sonda; nelle misure reali neve e acqua interstiziale alterano la lettura della sonda.'],
        sources=[
            dict(label='Haas e colleghi 1997 · Spessore del ghiaccio con induzione elettromagnetica e fori, Geophysics 62', url='https://epic2-clone.awi.de/1140/1/Haa1997a.pdf'),
            dict(label='Haas 1998 · Misure elettromagnetiche dello spessore da nave (AWI)', url='https://epic.awi.de/id/eprint/1142'),
        ],
        names=dict(yname='spessore del ghiaccio', gA='trivella', gB='induzione', y='spessore_m', g='metodo', chiave='sito', appaiato='TRUE',
                   disegno_testo='ogni sito è misurato con entrambi i metodi', direzione='less', direzione_testo='La sonda legge meno della trivella',
                   nnome='Coppie di misure', nunita='coppie', unit='m', titolo1='Spessore misurato nei siti con i due metodi', ylab='Spessore del ghiaccio [m]'),
        control_values=dict(n=dict(value=20, max=40)),
        variants=[dict(alternativa='direzionale'), dict(test='wilcoxon'), dict(n=10), dict(n=40)],
        observe={'3': 'I segmenti scendono in quasi tutti i siti: la sonda legge meno della trivella, e i siti con le differenze più grandi sono quelli delle creste di pressione.'},
        interpretation=['Con 20 siti la sonda legge in media [[v0|Differenza delle medie [m]]] m rispetto alla trivella, con intervallo al 95% da [[v0|Intervallo al 95%, limite inferiore [m]]] a [[v0|Intervallo al 95%, limite superiore [m]]] m; il test t appaiato dà p = [[v0|Valore p]], e con l’alternativa direzionale p = [[v1|Valore p]]. Il test dei ranghi conferma la sottostima con p = [[v2|Valore p]]. La potenza stimata passa da [[v3|Potenza stimata del test t]] con 10 siti a [[v4|Potenza stimata del test t]] con 40: il disegno appaiato elimina la grande variabilità dello spessore fra i siti e rende visibile una differenza dell’ordine di un decimetro.'],
        gen=dict(disegno='appaiato', n=40, mediana=1.6, sd_log=0.15, speciali=0.2, fattore=0.97, fattore2=0.78, errore_a=0.03, errore_b=0.06, nome_a='trivella', nome_b='induzione', cifre=3),
        columns=dict(sito='identificativo del sito', metodo='metodo di misura, trivella o induzione elettromagnetica', spessore_m='spessore del ghiaccio misurato, m'),
        dataset='Misure sintetiche appaiate dello spessore del ghiaccio marino in 40 siti',
        processing=['Spessore vero lognormale con mediana 1,6 m e deviazione standard 0,15 in log10.', 'Trivella: spessore vero più errore normale di 0,03 m.', 'Sonda: 0,97 volte lo spessore vero, 0,78 volte nel 20% dei siti su creste, più errore normale di 0,06 m.'],
        limits=['Nessun effetto della neve e nessuna dipendenza dalla salinità del ghiaccio.'],
    ),
    'M06-b': dict(
        planet='Dione b', family='plains', seed=6060,
        title='L’argilla nei suoli dei terrazzi fluviali di Dione b',
        question='Il suolo del terrazzo più antico di Dione b contiene più argilla di quello del terrazzo più giovane?',
        narrative=[
            'Nei terrazzi fluviali il suolo si forma a partire dai sedimenti depositati dal fiume, e la sua età è quella del terrazzo. Con il tempo l’alterazione dei minerali e il trasporto dell’argilla verso il basso costruiscono un orizzonte argillico: lungo i terrazzi del Little River, nella pianura costiera della Carolina del Nord, il contenuto di argilla del sottosuolo cresce linearmente con l’età dei terrazzi.',
            'Su Dione b sono stati campionati 30 profili sul terrazzo giovane, T1, e 30 sul terrazzo antico, T3, misurando la percentuale di argilla dell’orizzonte di accumulo. Nel generatore la media vale 14% su T1 e 19% su T3.',
            'L’indagine confronta i due terrazzi con un test di ipotesi e valuta quanti profili servono per riconoscere la differenza.',
        ],
        steps=[
            'Confronta i terrazzi con 10 profili per terrazzo e il test di Welch.',
            'Confronta i valori p dei tre test e quelli delle due alternative.',
            'Valuta la potenza con 5, 10 e 30 profili per terrazzo.',
        ],
        limitations=['Dati sintetici con profili indipendenti; nei terrazzi reali profili vicini sono simili, e il materiale di partenza può variare da un terrazzo all’altro.'],
        sources=[
            dict(label='Suther e Leigh 2020 · Morfologia dei suoli di una cronosequenza alluvionale del Little River', url='https://agris.fao.org/search/ru/records/65dea5227c7033e84beb2d67'),
            dict(label='Suther, Leigh e West 2021 · Chimica e mineralogia delle argille della stessa cronosequenza, Soil Systems 6', url='https://www.mdpi.com/2571-8789/6/1/1'),
        ],
        names=dict(yname='argilla nel sottosuolo', gA='T1', gB='T3', y='argilla_pct', g='terrazzo', chiave='campione', appaiato='FALSE',
                   disegno_testo='i profili dei due terrazzi sono indipendenti', direzione='greater', direzione_testo='T3 ha più argilla di T1',
                   nnome='Profili per terrazzo', nunita='profili per terrazzo', unit='%', titolo1='Argilla del sottosuolo nei due terrazzi', ylab='Argilla [%]'),
        control_values=dict(n=dict(value=10, max=30)),
        variants=[dict(alternativa='direzionale'), dict(test='wilcoxon'), dict(n=5), dict(n=30)],
        observe={'3': 'I due gruppi si sovrappongono in parte, e il centro del terrazzo antico sta più in alto; la differenza osservata cade nella coda della distribuzione di permutazione.'},
        interpretation=['Con 10 profili per terrazzo la media vale [[v0|Media T1 [%]]]% su T1 e [[v0|Media T3 [%]]]% su T3, con una differenza di [[v0|Differenza delle medie [%]]] punti e intervallo al 95% da [[v0|Intervallo al 95%, limite inferiore [%]]] a [[v0|Intervallo al 95%, limite superiore [%]]]. Il test di Welch bilaterale dà p = [[v0|Valore p]], quello direzionale p = [[v1|Valore p]]: se l’alternativa fosse scelta dopo aver visto i dati, la conclusione cambierebbe in modo indebito. Con 30 profili la differenza vale [[v4|Differenza delle medie [%]]] punti e p = [[v4|Valore p]]. La potenza stimata vale [[v3|Potenza stimata del test t]] con 5 profili, [[v0|Potenza stimata del test t]] con 10 e [[v4|Potenza stimata del test t]] con 30: con 10 profili per terrazzo l’effetto dell’età del suolo viene riconosciuto poco più di una volta su due.'],
        gen=dict(disegno='indipendente', n=30, media_a=14, sd_a=4, media_b=19, sd_b=5, bassi=0, salto_min=0, salto_max=0, minimo=2, nome_a='T1', nome_b='T3', cifre=1),
        columns=dict(campione='identificativo del profilo', terrazzo='terrazzo campionato, T1 giovane o T3 antico', argilla_pct='argilla dell’orizzonte di accumulo, % in peso'),
        dataset='Contenuto di argilla sintetico di 60 profili su due terrazzi fluviali',
        processing=['T1: argilla normale con media 14% e deviazione standard 4%.', 'T3: argilla normale con media 19% e deviazione standard 5%.', 'Valori inferiori al 2% portati al 2%.'],
        limits=['Nessuna correlazione spaziale fra profili e nessuna differenza di materiale di partenza.'],
    ),
    'M06-f': dict(
        planet='Dione f', family='rocky', seed=6066,
        title='La durezza del granito fresco e alterato di Dione f',
        question='Il granito alterato delle pareti di Dione f è meno duro di quello fresco, e quale test descrive meglio dati con alcuni valori molto bassi?',
        narrative=[
            'Lo sclerometro di Schmidt misura il rimbalzo di una massa battente sulla superficie della roccia: il numero di rimbalzo cresce con la durezza e con la resistenza a compressione. Il metodo suggerito dalla Società internazionale di meccanica delle rocce, rivisto da Aydin nel 2009, ne standardizza l’uso; su graniti della Malesia il granito fresco ha dato valori sopra 55 e quello poco alterato fra 35 e 55.',
            'Sulle pareti di Dione f sono stati misurati 30 punti di granito fresco e 30 di granito alterato. Nel generatore il fresco ha media 58 e deviazione standard 4, l’alterato media 52 e deviazione standard 7; il 15% dei punti alterati cade in chiazze più degradate, con rimbalzi più bassi di 10–25 unità.',
            'A questo livello la scelta del test, dell’alternativa e del numero di misure spetta allo studente, che deve giustificarla rispetto alla forma dei dati.',
        ],
        steps=[
            'Confronta fresco e alterato con 8 punti per gruppo e i tre test.',
            'Valuta l’effetto delle chiazze degradate sulla media, sulla dispersione e sul valore p del test di Welch.',
            'Scegli il numero di punti necessario per una potenza di almeno 0,9 e motiva la scelta del test.',
        ],
        limitations=['Dati sintetici: un valore per punto; il metodo suggerito prescrive più impatti per punto e una sintesi dei valori più alti.'],
        sources=[
            dict(label='Aydin 2009 · ISRM suggested method per il rimbalzo dello sclerometro di Schmidt, IJRMMS 46', url='https://doi.org/10.1016/j.ijrmms.2008.01.020'),
            dict(label='Ghazali e colleghi 2022 · Sclerometro e gradi di alterazione del granito, Warta Geologi 48', url='https://gsm.org.my/articles/warta-481-geological-note-3/'),
        ],
        names=dict(yname='rimbalzo dello sclerometro', gA='fresco', gB='alterato', y='rimbalzo', g='granito', chiave='campione', appaiato='FALSE',
                   disegno_testo='i punti misurati sui due tipi di granito sono indipendenti', direzione='less', direzione_testo='L’alterato rimbalza meno del fresco',
                   nnome='Punti per gruppo', nunita='punti per gruppo', unit='R', titolo1='Rimbalzo dello sclerometro sul granito', ylab='Numero di rimbalzo R'),
        control_values=dict(n=dict(value=8, max=30)),
        variants=[dict(test='wilcoxon'), dict(test='permutazione'), dict(n=30), dict(n=15)],
        observe={'3': 'Il gruppo alterato ha una dispersione maggiore e alcuni valori molto bassi, che allungano verso il basso il suo diagramma a scatola.'},
        interpretation=['Con 8 punti per gruppo la differenza delle medie vale [[v0|Differenza delle medie [R]]] unità, con intervallo al 95% da [[v0|Intervallo al 95%, limite inferiore [R]]] a [[v0|Intervallo al 95%, limite superiore [R]]]. Il test di Welch dà p = [[v0|Valore p]], quello dei ranghi p = [[v1|Valore p]] e le permutazioni p = [[v2|Valore p]]. Le chiazze degradate aumentano la dispersione dell’alterato e riducono la statistica t, mentre il test dei ranghi le tratta come valori bassi qualsiasi. La potenza stimata del test t vale [[v0|Potenza stimata del test t]] con 8 punti, [[v4|Potenza stimata del test t]] con 15 e [[v3|Potenza stimata del test t]] con 30.'],
        gen=dict(disegno='indipendente', n=30, media_a=58, sd_a=4, media_b=52, sd_b=7, bassi=0.15, salto_min=10, salto_max=25, minimo=10, nome_a='fresco', nome_b='alterato', cifre=0),
        columns=dict(campione='identificativo del punto di misura', granito='stato del granito, fresco o alterato', rimbalzo='numero di rimbalzo dello sclerometro'),
        dataset='Rimbalzi sintetici dello sclerometro su 60 punti di granito fresco e alterato',
        processing=['Fresco: rimbalzo normale con media 58 e deviazione standard 4.', 'Alterato: rimbalzo normale con media 52 e deviazione standard 7; il 15% dei punti ridotto di 10–25 unità.', 'Valori arrotondati all’unità e limitati inferiormente a 10.'],
        limits=['Nessuna dipendenza dall’orientazione dello strumento o dall’umidità della roccia.'],
    ),
}
