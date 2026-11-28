# M01 · Dati e misura: ripetibilità, taratura con standard, correzione e convalida con esclusione a turno.
CODE = r"""# Standard con valore di riferimento e campioni incogniti; si conservano le prime repliche scelte.
d <- observations[observations$replica <= p$repliche, ]
std <- d[d$tipo == "standard", ]
cmp <- d[d$tipo == "campione", ]
stopifnot(nrow(std) > 0, nrow(cmp) > 0, length(unique(std$codice)) >= 5)

# Ripetibilità: deviazione standard delle repliche di ogni standard, combinata su tutti gli standard.
# Taratura: retta delle letture contro i valori di riferimento; distorsione: lettura media meno riferimento.
media_std <- aggregate(cbind(lettura, riferimento) ~ codice, data = std, FUN = mean)
ripetibilita <- if (p$repliche > 1) sqrt(mean(tapply(std$lettura, std$codice, var))) else NA_real_
taratura <- lm(lettura ~ riferimento, data = std)
a <- unname(coef(taratura)[1]); b <- unname(coef(taratura)[2])
distorsione <- media_std$lettura - media_std$riferimento

# Correzione secondo il modello scelto e convalida: ogni standard è escluso a turno, il modello è
# stimato sugli altri e la sua lettura media è corretta e confrontata con il riferimento.
correggi <- function(y, dati) {
  m <- aggregate(cbind(lettura, riferimento) ~ codice, data = dati, FUN = mean)
  switch(p$modello,
    nessuna = y,
    offset = y - mean(m$lettura - m$riferimento),
    lineare = { cf <- coef(lm(lettura ~ riferimento, data = dati)); (y - cf[1]) / cf[2] })
}
convalida <- sapply(media_std$codice, function(k)
  correggi(media_std$lettura[media_std$codice == k], std[std$codice != k, ]) - media_std$riferimento[media_std$codice == k])
media_cmp <- aggregate(lettura ~ codice, data = cmp, FUN = mean)
media_cmp$corretto <- correggi(media_cmp$lettura, std)
s_res <- summary(taratura)$sigma
n_tar <- nrow(std)
sxx <- sum((std$riferimento - mean(std$riferimento))^2)
media_cmp$incertezza <- if (p$modello == "lineare")
  s_res / b * sqrt(1 / p$repliche + 1 / n_tar + (media_cmp$lettura - mean(std$lettura))^2 / (b^2 * sxx)) else
  s_res / sqrt(p$repliche)
metrics <- metric(
  "Standard usati" = nrow(media_std),
  "Repliche per misura" = p$repliche,
  "Ripetibilità [{{unit}}]" = f(ripetibilita),
  "Pendenza della taratura" = f(b, 5),
  "Intercetta della taratura [{{unit}}]" = f(a),
  "Distorsione media senza correzione [{{unit}}]" = f(mean(distorsione)),
  "Errore di convalida (RMSE) [{{unit}}]" = f(sqrt(mean(convalida^2))),
  "Media dei campioni corretti [{{unit}}]" = f(mean(media_cmp$corretto), 5)
)
data <- data.frame(codice = media_cmp$codice, lettura_media = round(media_cmp$lettura, 4),
                   corretto = round(media_cmp$corretto, 4), incertezza = round(media_cmp$incertezza, 4))

# Scarti fra lettura e riferimento degli standard, con lo zero dello strumento perfetto e la retta di
# taratura espressa come scarto; valori corretti dei campioni con barre di due incertezze tipo.
g1 <- ggplot(std, aes(x = riferimento, y = lettura - riferimento)) +
  geom_hline(yintercept = 0, linetype = 2, colour = "grey45") +
  geom_abline(slope = b - 1, intercept = a, colour = col_geo[2], linewidth = 1) +
  geom_point(colour = col_geo[1], size = 2.4, alpha = 0.75) +
  labs(title = "{{titolo1}}", subtitle = "Tratteggio: strumento senza errori; linea: taratura stimata",
       x = "Valore di riferimento [{{unit}}]", y = "Lettura meno riferimento [{{unit}}]")
media_cmp$codice <- factor(media_cmp$codice, levels = media_cmp$codice[order(media_cmp$corretto)])
g2 <- ggplot(media_cmp, aes(x = codice, y = corretto)) +
  geom_errorbar(aes(ymin = corretto - 2 * incertezza, ymax = corretto + 2 * incertezza), width = 0, colour = col_geo[1]) +
  geom_point(colour = col_geo[2], size = 2.2) +
  coord_flip() + theme(axis.text.y = element_text(size = 10)) +
  labs(title = "{{titolo2}}", subtitle = paste("Correzione:", p$modello, "· barre: due incertezze tipo"),
       x = NULL, y = "{{ylab2}}")
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M01',
    prerequisites=['M01', 'M07'],
    preparation='Media e deviazione standard, retta ai minimi quadrati, errore sistematico ed errore casuale di una misura.',
    formula=r'\begin{gathered}y_{ij}=a+b\,x_i+\varepsilon_{ij},\qquad \hat x_0=\frac{\bar y_0-a}{b}\\ s_{\hat x_0}=\frac{s}{b}\sqrt{\frac1m+\frac1n+\frac{(\bar y_0-\bar y)^2}{b^2 S_{xx}}}\end{gathered}',
    formulaExplanation='y_ij è la j-esima lettura dello standard i, con valore di riferimento x_i. La retta di taratura stima a e b; un campione letto m volte con media ȳ₀ si converte nel valore x̂₀. La sua incertezza tipo dipende dalla dispersione s dei residui, dal numero n delle letture di taratura e dalla distanza di ȳ₀ dal centro della taratura; S_xx è la somma dei quadrati degli scarti dei riferimenti dalla loro media.',
    controls=[
        dict(key='modello', type='select', label='Correzione delle letture', value='lineare',
             options=[dict(value='lineare', label='Retta di taratura'), dict(value='offset', label='Sola distorsione media'), dict(value='nessuna', label='Nessuna correzione')]),
        dict(key='repliche', type='number', label='Repliche per misura', value=3, min=1, max=5, step=1),
    ],
    code=CODE,
    limitations=[
        'La convalida esclude uno standard alla volta: con pochi standard l’errore di convalida è a sua volta incerto.',
        'L’incertezza dei campioni presuppone che la loro matrice si comporti come quella degli standard.',
    ],
    sources=[
        dict(label='BIPM · JCGM, guida all’espressione dell’incertezza di misura', url='https://www.bipm.org/en/committees/jc/jcgm/publications'),
        dict(label='R · documentazione di lm', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html'),
    ],
    reading='Con la correzione [[p.modello]] e [[p.repliche]] repliche per misura, la ripetibilità vale [[Ripetibilità [{{unit}}]]] {{unit}} e la retta di taratura ha pendenza [[Pendenza della taratura]] e intercetta [[Intercetta della taratura [{{unit}}]]] {{unit}}. La convalida con esclusione a turno degli standard dà un errore quadratico medio di [[Errore di convalida (RMSE) [{{unit}}]]] {{unit}}; senza correzione la distorsione media vale [[Distorsione media senza correzione [{{unit}}]]] {{unit}}. La media dei campioni corretti è [[Media dei campioni corretti [{{unit}}]]] {{unit}}.',
    variants=[dict(modello='nessuna'), dict(modello='offset'), dict(repliche=1)],
    guide=dict(
        introduction='Una misura è utile quando se ne conoscono l’errore casuale e l’errore sistematico. La soluzione misura la ripetibilità dalle repliche, stima la retta di taratura con gli standard, confronta tre modelli di correzione con una convalida che esclude a turno ciascuno standard e corregge i campioni con la loro incertezza.',
        hints=[
            'Che cosa distingue la ripetibilità, calcolata dalle repliche, dalla distorsione, calcolata dal confronto con i riferimenti?',
            'Se lo strumento legge sempre il 10% in meno, sottrarre una distorsione costante basta a correggerlo?',
            'Perché valutare un modello di correzione sugli stessi standard usati per stimarlo dà un errore troppo ottimista?',
        ],
        stages=[
            dict(title='Separare standard e campioni', blocks=[0],
                 explanation='Il codice conserva le prime repliche scelte per ciascuna misura e separa gli standard, con valore di riferimento noto, dai campioni da correggere. Il controllo richiede almeno cinque standard, un minimo ragionevole per stimare una retta e convalidarla.',
                 observe='Con i parametri iniziali gli standard sono [[v0|Standard usati]], ciascuno con [[v0|Repliche per misura]] letture.'),
            dict(title='Misurare ripetibilità e distorsione', blocks=[1],
                 explanation='La ripetibilità è la deviazione standard delle repliche di uno stesso standard, combinata su tutti gli standard come radice della media delle varianze. La retta di taratura descrive le letture in funzione dei riferimenti: pendenza 1 e intercetta 0 indicherebbero uno strumento privo di errori sistematici. La distorsione di uno standard è la differenza fra la sua lettura media e il riferimento.',
                 observe='La ripetibilità vale [[v0|Ripetibilità [{{unit}}]]] {{unit}}, la pendenza [[v0|Pendenza della taratura]] e l’intercetta [[v0|Intercetta della taratura [{{unit}}]]] {{unit}}; in media le letture differiscono dai riferimenti di [[v0|Distorsione media senza correzione [{{unit}}]]] {{unit}}.'),
            dict(title='Correggere e convalidare', blocks=[2],
                 explanation='La funzione correggi applica il modello scelto: nessuna correzione, sottrazione della distorsione media oppure inversione della retta di taratura. La convalida esclude a turno uno standard, stima il modello sugli altri e confronta il valore corretto con il riferimento escluso; l’errore quadratico medio di queste differenze stima l’accuratezza su un campione nuovo. L’incertezza dei campioni segue la formula della taratura inversa.',
                 observe='Con la retta di taratura l’errore di convalida vale [[v0|Errore di convalida (RMSE) [{{unit}}]]] {{unit}}, contro [[v1|Errore di convalida (RMSE) [{{unit}}]]] {{unit}} senza correzione e [[v2|Errore di convalida (RMSE) [{{unit}}]]] {{unit}} con la sola distorsione media.'),
            dict(title='Rappresentare taratura e campioni', blocks=[3],
                 explanation='Il primo grafico riporta lo scarto fra lettura e riferimento di ogni replica degli standard, con lo zero dello strumento perfetto e la retta di taratura espressa come scarto: una distorsione costante sposta la retta in verticale, un errore di pendenza la inclina. Il secondo grafico mostra i campioni corretti, ordinati per valore, con barre di due incertezze tipo.',
                 observe=''),
        ],
        interpretation=[],
        alternatives=[
            'Una taratura pesata, con pesi inversamente proporzionali alla varianza delle repliche, è adatta quando la ripetibilità peggiora con il livello del segnale.',
            'Con molti standard e un intervallo ampio, una taratura quadratica può descrivere una risposta curva; la convalida indica se il termine aggiuntivo migliora davvero l’accuratezza.',
        ],
        pitfalls=[
            'Confrontare i modelli con i residui sugli stessi standard usati per stimarli premia sempre il modello più flessibile; la convalida con esclusione a turno evita questo errore.',
            'Con una sola replica la ripetibilità non è stimabile: la deviazione standard richiede almeno due letture dello stesso standard.',
            'Applicare la taratura fuori dall’intervallo dei riferimenti è un’estrapolazione.',
        ],
    ),
)

WORLDS = {
    'M01-e': dict(
        planet='Elio e', family='rocky', seed=1015,
        title='Taratura di uno spettrometro portatile per il ferro delle rocce di Elio e',
        question='Di quanto sbaglia lo spettrometro portatile sul ferro delle rocce, e quale correzione rende le misure di terreno confrontabili con quelle di laboratorio?',
        narrative=[
            'Gli spettrometri portatili a fluorescenza di raggi X misurano la composizione chimica delle rocce direttamente sull’affioramento. Le calibrazioni di fabbrica e gli effetti di matrice, cioè l’assorbimento o il rinforzo dei raggi X da parte degli altri elementi del campione, producono errori sistematici; per questo i laboratori costruiscono una curva di taratura per ciascun elemento con materiali di riferimento certificati.',
            'Sulle pareti rocciose di Elio e lo strumento ha letto cinque volte ciascuno nove materiali di riferimento, con contenuto di ossido di ferro Fe₂O₃ fra 9 e 172 g/kg, e 24 campioni di affioramento. Nel generatore la lettura vale 3,5 g/kg più l’86% del valore vero, con una ripetibilità che peggiora al crescere del ferro.',
            'L’indagine stima la ripetibilità e la retta di taratura, confronta tre modelli di correzione con una convalida che esclude a turno ciascun materiale di riferimento e corregge i campioni di affioramento con la loro incertezza.',
        ],
        steps=[
            'Leggi la ripetibilità e la retta di taratura con tre repliche.',
            'Confronta l’errore di convalida senza correzione, con la sola distorsione media e con la retta.',
            'Riduci le repliche a una e osserva l’effetto sull’incertezza dei campioni corretti.',
        ],
        limitations=['Dati sintetici: la risposta dello strumento è lineare e uguale per tutte le matrici; nelle rocce reali la correzione dipende anche dalla composizione e dalla superficie del campione.'],
        sources=[
            dict(label='Montana State University ICAL · Analisi pXRF con standard di riferimento', url='https://physics.montana.edu/ical/tutorials-technical-reports/pXRF%20Standards-Based%20Analysis.pdf'),
            dict(label='CAMIRO 2013 · Controllo di qualità degli analizzatori XRF portatili', url='https://www.appliedgeochemists.org/sites/default/files/images/images-old/stories/XRF/pXRF%20Report%20Phase%20I%20Report%20rev%20Oct%202013.pdf'),
        ],
        names=dict(unit='g/kg', titolo1='Taratura dello spettrometro per Fe₂O₃', titolo2='Fe₂O₃ corretto nei campioni di affioramento', ylab2='Fe₂O₃ corretto [g/kg]'),
        observe={'3': 'Gli scarti sono positivi sotto circa 25 g/kg e negativi oltre, e crescono in valore assoluto con il contenuto di ferro: la retta degli scarti è inclinata, e l’errore sistematico dello strumento è soprattutto un errore di pendenza. Anche la dispersione delle repliche cresce con il ferro.'},
        interpretation=[
            'Lo spettrometro ha pendenza [[v0|Pendenza della taratura]] e intercetta [[v0|Intercetta della taratura [g/kg]]] g/kg: sovrastima i contenuti bassi e sottostima quelli elevati. La sola distorsione media corregge male un errore di pendenza: l’errore di convalida passa da [[v1|Errore di convalida (RMSE) [g/kg]]] g/kg senza correzione a [[v2|Errore di convalida (RMSE) [g/kg]]] g/kg, mentre la retta di taratura lo porta a [[v0|Errore di convalida (RMSE) [g/kg]]] g/kg, vicino alla ripetibilità di [[v0|Ripetibilità [g/kg]]] g/kg. La media dei campioni di affioramento passa da [[v1|Media dei campioni corretti [g/kg]]] g/kg letti a [[v0|Media dei campioni corretti [g/kg]]] g/kg corretti.',
        ],
        gen=dict(a=3.5, b=0.86, s0=0.6, s1=0.02, repliche=5, cifre=1,
                 riferimenti=[9, 21, 35, 50, 68, 89, 104, 135, 172], nomi_standard=['MRC-%d' % i for i in range(1, 10)],
                 campioni=[104.7, 119.0, 125.4, 143.1, 118.8, 140.7, 33.5, 85.9, 143.2, 107.9, 138.1, 43.6, 86.3, 59.6, 95.3, 98.9, 31.6, 56.0, 63.5, 140.0, 121.9, 49.2, 125.7, 46.7], nomi_campioni=['AF%02d' % i for i in range(1, 25)]),
        columns=dict(tipo='standard di riferimento oppure campione di affioramento', codice='identificativo dello standard o del campione', riferimento='valore certificato di Fe₂O₃ degli standard, g/kg', replica='numero della lettura ripetuta', lettura='lettura dello spettrometro, g/kg'),
        dataset='Letture sintetiche di uno spettrometro portatile su 9 standard e 24 campioni, cinque repliche ciascuno',
        processing=['Lettura = 3,5 + 0,86 · valore vero g/kg.', 'Errore casuale normale con deviazione standard 0,6 + 0,02 · valore vero g/kg.', 'Valori veri dei campioni fra 30 e 150 g/kg.'],
        limits=['Nessun effetto della superficie, dell’umidità o della granulometria del campione.'],
    ),
    'M01-f': dict(
        planet='Elio f', family='barren', seed=1016,
        title='Le sonde di temperatura della regolite di Elio f',
        question='Le sonde infisse nella regolite di Elio f misurano la temperatura con un errore inferiore a 0,1 K, e quale correzione serve per arrivarci?',
        narrative=[
            'Il flusso di calore che esce dall’interno di un corpo planetario si ricava dal gradiente di temperatura nel sottosuolo e dalla conducibilità termica. Le missioni Apollo 15 e 17 infissero nella regolite lunare sonde con termometri a resistenza di platino, fino a 2,5 m di profondità, e ottennero flussi di 21 e 16 mW/m².',
            'Prima dell’installazione su Elio f la sonda è stata tarata in un bagno termostatico a dieci temperature fra 205 e 295 K, con cinque letture per temperatura; nel foro ha poi registrato cinque letture a ciascuna di otto profondità fra 0,5 e 2,4 m. Nel generatore la lettura vale 1,0065 volte la temperatura vera meno 1,8 K, con una ripetibilità di 0,02 K.',
            'La temperatura assoluta descrive il regime termico della regolite, il gradiente serve a stimare il flusso di calore. L’indagine valuta quale correzione porta l’errore sotto 0,1 K e quale errore resta sul gradiente.',
        ],
        steps=[
            'Leggi ripetibilità, pendenza e intercetta della taratura.',
            'Confronta l’errore di convalida dei tre modelli di correzione con la soglia di 0,1 K.',
            'Osserva i valori corretti delle otto profondità e la loro crescita con la profondità.',
        ],
        limitations=['Dati sintetici: la risposta della sonda è lineare e stabile nel tempo; le sonde reali possono derivare fra la taratura e l’installazione.'],
        sources=[
            dict(label='Langseth 1977 · Lunar heat-flow experiment, rapporto finale (NASA NTRS)', url='https://ntrs.nasa.gov/citations/19780010035'),
            dict(label='NASA PDS · Apollo 17 Heat Flow Experiment, descrizione dello strumento', url='https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollodoc/document_a17/instruments/a17a_hfe.txt'),
            dict(label='NASA NTRS · Recupero dei metadati degli esperimenti di flusso di calore Apollo', url='https://ntrs.nasa.gov/citations/20150004428'),
        ],
        names=dict(unit='K', titolo1='Taratura della sonda in bagno termostatico', titolo2='Temperatura corretta alle profondità del foro', ylab2='Temperatura corretta [K]'),
        observe={'3': 'Gli scarti crescono con la temperatura: nel generatore la sonda legge 0,47 K in meno a 205 K, zero verso 277 K e 0,12 K in più a 295 K. Le otto profondità del foro, da P050 a P240, mostrano una crescita regolare della temperatura corretta con la profondità.'},
        interpretation=[
            'Senza correzione l’errore di convalida vale [[v1|Errore di convalida (RMSE) [K]]] K e con la sola distorsione media [[v2|Errore di convalida (RMSE) [K]]] K: entrambi oltre la soglia di 0,1 K, perché l’errore della sonda cambia con la temperatura. La retta di taratura lo riduce a [[v0|Errore di convalida (RMSE) [K]]] K, vicino alla ripetibilità di [[v0|Ripetibilità [K]]] K.',
            'Per il flusso di calore conta il gradiente, cioè una differenza di temperatura fra profondità diverse. Nella differenza l’intercetta si elide e resta soltanto l’errore di pendenza: senza correzione il gradiente risulterebbe più alto dello 0,65%, mentre la temperatura assoluta sarebbe sbagliata di alcuni decimi di kelvin.',
        ],
        gen=dict(a=-1.8, b=1.0065, s0=0.02, s1=0, repliche=5, cifre=3,
                 riferimenti=[205, 215, 225, 235, 245, 255, 265, 275, 285, 295], nomi_standard=['B%d' % t for t in range(205, 300, 10)],
                 campioni=[round(250.5 + 1.75 * z, 4) for z in (0.5, 0.8, 1.0, 1.3, 1.6, 1.9, 2.2, 2.4)],
                 nomi_campioni=['P%03d' % z for z in (50, 80, 100, 130, 160, 190, 220, 240)]),
        columns=dict(tipo='standard del bagno termostatico oppure profondità del foro', codice='temperatura nominale del bagno (B) o profondità in cm (P)', riferimento='temperatura di riferimento del bagno, K', replica='numero della lettura ripetuta', lettura='lettura della sonda, K'),
        dataset='Letture sintetiche di una sonda di temperatura: taratura a 10 temperature e 8 profondità nel foro, cinque repliche ciascuna',
        processing=['Lettura = 1,0065 · temperatura vera − 1,8 K.', 'Errore casuale normale con deviazione standard 0,02 K.', 'Temperatura vera nel foro: 250,5 + 1,75 z K, con z profondità in metri.'],
        limits=['Nessuna deriva della sonda e nessuna oscillazione stagionale nel foro.'],
    ),
}
