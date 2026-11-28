# M08 · Analisi multivariata: componenti principali e raggruppamento, confrontati con una classe indipendente.
CODE = r"""# {{oggetti}}: la colonna classe ({{classe_def}}) resta fuori dall'analisi e serve soltanto al
# confronto finale. Nella preparazione logaritmica le variabili positive e asimmetriche passano ai log10.
v <- if (p$variabili == "tutte") c({{tutte}}) else c({{ridotte}})
logv <- intersect(v, c({{logvars}}))
X <- as.matrix(observations[, v])
stopifnot(!anyNA(X), all(X[, logv] > 0))
if (p$trasformazione == "log") X[, logv] <- log10(X[, logv])
Z <- scale(X, center = TRUE, scale = p$trasformazione != "originali")

# Componenti principali della matrice preparata. Il segno di ogni componente è arbitrario: lo si fissa
# in modo che la variabile con il peso maggiore in valore assoluto abbia peso positivo.
pca <- prcomp(Z, center = FALSE, scale. = FALSE)
segno <- apply(pca$rotation, 2, function(r) sign(r[which.max(abs(r))]))
pca$rotation <- sweep(pca$rotation, 2, segno, `*`)
pca$x <- sweep(pca$x, 2, segno, `*`)
quota <- 100 * pca$sdev^2 / sum(pca$sdev^2)
principale <- function(j) rownames(pca$rotation)[which.max(abs(pca$rotation[, j]))]

# Gruppi nello spazio completo della matrice preparata: k-medie con 25 partenze oppure legame di Ward.
gruppo <- if (p$metodo == "kmedie") kmeans(Z, centers = p$k, nstart = 25)$cluster else
  cutree(hclust(dist(Z), method = "ward.D2"), k = p$k)
gruppo <- rank(tapply(pca$x[, 1], gruppo, mean))[gruppo]

# Silhouette: per ogni campione confronta la distanza media dal proprio gruppo (a) con quella dal gruppo
# vicino più prossimo (b). L'indice di Rand corretto misura l'accordo con la classe di campo.
D <- as.matrix(dist(Z))
sil <- sapply(seq_len(nrow(Z)), function(i) {
  propri <- gruppo == gruppo[i] & seq_len(nrow(Z)) != i
  if (!any(propri)) return(0)
  a <- mean(D[i, propri])
  b <- min(tapply(D[i, gruppo != gruppo[i]], gruppo[gruppo != gruppo[i]], mean))
  (b - a) / max(a, b)
})
coppie <- function(x) sum(x * (x - 1) / 2)
tab <- table(observations$classe, gruppo)
attese <- coppie(rowSums(tab)) * coppie(colSums(tab)) / coppie(nrow(Z))
ari <- (coppie(tab) - attese) / ((coppie(rowSums(tab)) + coppie(colSums(tab))) / 2 - attese)

# Risultati: quota di varianza delle componenti, variabili dominanti, gruppi e accordo con le classi.
nomi <- c(log = "logaritmi standardizzati", standard = "valori standardizzati",
          originali = "valori originali centrati")
metrics <- metric(
  "Campioni" = nrow(Z),
  "Variabili usate" = ncol(Z),
  "Trasformazione" = nomi[[p$trasformazione]],
  "Varianza di PC1 [%]" = f(quota[1]),
  "Varianza di PC1 e PC2 [%]" = f(sum(quota[1:2])),
  "Componenti per l’80% della varianza" = which(cumsum(quota) >= 80)[1],
  "Variabile principale di PC1" = principale(1),
  "Peso della variabile principale di PC1" = f(max(abs(pca$rotation[, 1]))),
  "Variabile principale di PC2" = principale(2),
  "Metodo di raggruppamento" = c(kmedie = "k-medie", ward = "legame di Ward")[[p$metodo]],
  "Numerosità dei gruppi" = paste(as.vector(table(gruppo)), collapse = ", "),
  "Silhouette media" = f(mean(sil)),
  "Indice di Rand corretto" = f(ari)
)
data <- data.frame(campione = observations$campione, classe = observations$classe, PC1 = round(pca$x[, 1], 3),
                   PC2 = round(pca$x[, 2], 3), gruppo = gruppo, silhouette = round(sil, 3))

# Piano delle prime due componenti con le direzioni delle variabili; tabella fra classi e gruppi;
# profilo dei gruppi come media standardizzata di ciascuna variabile.
sc <- data.frame(pca$x[, 1:2], gruppo = factor(gruppo), classe = observations$classe)
lunghezza <- 0.9 * max(abs(pca$x[, 1:2]))
frecce <- data.frame(var = rownames(pca$rotation), x = lunghezza * pca$rotation[, 1],
                     y = lunghezza * pca$rotation[, 2])
# Etichette sfalsate in verticale quando si sovrapporrebbero: la larghezza stimata dipende dal numero
# di caratteri del nome.
frecce$lx <- 1.15 * frecce$x
frecce$ly <- 1.15 * frecce$y
passo <- 0.08 * diff(range(c(pca$x[, 2], frecce$ly)))
carattere <- 0.011 * diff(range(c(pca$x[, 1], frecce$lx)))
for (i in seq_len(nrow(frecce))[-1]) {
  prima <- seq_len(i - 1)
  larghe <- abs(frecce$lx[prima] - frecce$lx[i]) <
    carattere * (nchar(frecce$var[prima]) + nchar(frecce$var[i])) / 2
  while (any(larghe & abs(frecce$ly[prima] - frecce$ly[i]) < passo)) frecce$ly[i] <- frecce$ly[i] - passo
}
g1 <- ggplot(sc, aes(PC1, PC2)) +
  geom_hline(yintercept = 0, colour = "grey75") + geom_vline(xintercept = 0, colour = "grey75") +
  geom_point(aes(colour = gruppo, shape = classe), size = 2.6, alpha = 0.85) +
  geom_segment(data = frecce, aes(x = 0, y = 0, xend = x, yend = y), inherit.aes = FALSE,
               arrow = arrow(length = unit(0.18, "cm")), colour = "#273E4A") +
  geom_label(data = frecce, aes(x = lx, y = ly, label = var), inherit.aes = FALSE,
             size = 4.3, label.size = 0, fill = "#F5F6F3", alpha = 0.8) +
  scale_colour_manual(values = col_geo) +
  labs(title = "{{titolo1}}",
       subtitle = sprintf("PC1 %.0f%% e PC2 %.0f%% della varianza · colore: gruppo, forma: classe",
                          quota[1], quota[2]),
       x = sprintf("PC1 (%.0f%%)", quota[1]), y = sprintf("PC2 (%.0f%%)", quota[2])) +
  guides(colour = guide_legend(nrow = 1), shape = guide_legend(nrow = 2))
ct <- as.data.frame(tab)
names(ct) <- c("classe", "gruppo", "n")
g2 <- ggplot(ct, aes(gruppo, classe, fill = n)) + geom_tile(colour = "#F5F6F3", linewidth = 1) +
  geom_text(aes(label = n), size = 5.5, colour = ifelse(ct$n > max(ct$n) / 2, "white", "#122D3B")) +
  scale_fill_gradient(low = "#E3ECEA", high = col_geo[1], limits = c(0, max(ct$n)), guide = "none") +
  labs(title = "Classi di campo e gruppi", subtitle = paste("Indice di Rand corretto", f(ari, 2)),
       x = "Gruppo", y = NULL)
prof <- aggregate(as.data.frame(scale(X)), list(gruppo = gruppo), mean)
prof <- data.frame(gruppo = factor(rep(prof$gruppo, ncol(X))),
                   variabile = factor(rep(colnames(X), each = nrow(prof)), levels = rev(colnames(X))),
                   media = unlist(prof[, -1], use.names = FALSE))
g3 <- ggplot(prof, aes(gruppo, variabile, fill = media)) + geom_tile(colour = "#F5F6F3", linewidth = 1) +
  geom_text(aes(label = sprintf("%.1f", round(media, 1) + 0)), size = 4.6) +
  scale_fill_gradient2(low = col_geo[1], mid = "#F5F6F3", high = col_geo[2], midpoint = 0, guide = "none") +
  labs(title = "Profilo dei gruppi", subtitle = "Media standardizzata di ogni variabile",
       x = "Gruppo", y = NULL)
plots <- list(g1, g2, g3)
"""


def q(*xs):
    return ', '.join('"' + x + '"' for x in xs)


MODULE = dict(
    id='M08',
    prerequisites=['M07', 'M08'],
    preparation='Media, deviazione standard e correlazione; prodotto scalare fra vettori; distanza euclidea; logaritmi decimali.',
    formula=r'\begin{gathered}z_{ij}=\dfrac{x_{ij}-\bar x_j}{s_j},\qquad \mathbf{S}\,\mathbf{u}_k=\lambda_k\,\mathbf{u}_k\\ q_k=\dfrac{\lambda_k}{\sum_j \lambda_j},\qquad s_i=\dfrac{b_i-a_i}{\max(a_i,\,b_i)}\end{gathered}',
    formulaExplanation='Ogni variabile, eventualmente trasformata nei logaritmi, viene centrata e divisa per la propria deviazione standard s_j. Gli autovettori u_k della matrice di covarianza S dei dati preparati sono le direzioni principali, gli autovalori λ_k le varianze lungo di esse e q_k la quota di varianza della componente k. La silhouette s_i confronta la distanza media a_i del campione i dal proprio gruppo con la distanza media b_i dal gruppo vicino: valori prossimi a 1 indicano gruppi compatti e separati.',
    controls=[
        dict(key='variabili', type='select', label='Variabili incluse', value='tutte',
             options=[dict(value='tutte', label='Tutte le variabili misurate'), dict(value='ridotte', label='{{ridotte_label}}')]),
        dict(key='trasformazione', type='select', label='Preparazione delle variabili', value='log',
             options=[dict(value='log', label='Logaritmi delle variabili positive, poi standardizzazione'),
                      dict(value='standard', label='Standardizzazione dei valori misurati'),
                      dict(value='originali', label='Valori originali, soltanto centrati')]),
        dict(key='metodo', type='select', label='Metodo di raggruppamento', value='kmedie',
             options=[dict(value='kmedie', label='k-medie con 25 partenze casuali'), dict(value='ward', label='Gerarchico con legame di Ward')]),
        dict(key='k', type='number', label='Numero di gruppi', value=3, min=2, max=6, step=1),
    ],
    code=CODE,
    limitations=[
        'Le componenti principali riassumono correlazioni lineari; relazioni curve fra le variabili richiedono trasformazioni o metodi non lineari.',
        'Gruppi e componenti descrivono il campione analizzato: la loro stabilità va verificata con dati indipendenti o con il ricampionamento.',
    ],
    sources=[
        dict(label='R · documentazione di prcomp', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/prcomp.html'),
        dict(label='R · documentazione di kmeans', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/kmeans.html'),
        dict(label='R · documentazione di hclust', url='https://stat.ethz.ch/R-manual/R-devel/library/stats/html/hclust.html'),
        dict(label='Rousseeuw 1987 · Silhouettes, J. Comput. Appl. Math. 20', url='https://doi.org/10.1016/0377-0427(87)90125-7'),
        dict(label='Hubert e Arabie 1985 · Comparing partitions, J. Classification 2', url='https://doi.org/10.1007/BF01908075'),
    ],
    reading='L’analisi usa [[Campioni]] campioni e [[Variabili usate]] variabili, preparate come [[Trasformazione]]. La variabile con il peso maggiore nella prima componente è [[Variabile principale di PC1]]; varianza spiegata dalla prima componente: [[Varianza di PC1 [%]]]%, dalle prime due: [[Varianza di PC1 e PC2 [%]]]%. Il raggruppamento con [[Metodo di raggruppamento]] in [[p.k]] gruppi produce gruppi di [[Numerosità dei gruppi]] campioni, con silhouette media [[Silhouette media]] e indice di Rand corretto [[Indice di Rand corretto]] rispetto alle classi {{classi_del}}.',
    variants=[dict(variabili='ridotte'), dict(trasformazione='originali')],
    seed_help='Il seme fissa le partenze casuali di k-medie; le componenti principali e il legame di Ward non dipendono dal seme.',
    guide=dict(
        introduction='Quando ogni campione è descritto da molte variabili, l’analisi delle componenti principali cerca le poche direzioni lungo cui i campioni differiscono di più, e il raggruppamento cerca insiemi di campioni simili fra loro. La soluzione prepara le variabili, legge le componenti attraverso i pesi delle variabili, forma i gruppi e li confronta con una classificazione indipendente, che il calcolo non usa.',
        hints=[
            'Se una variabile ha una varianza cento volte maggiore delle altre, quale direzione sceglie la prima componente quando le variabili restano nelle unità originali?',
            'La classe di ciascun campione non entra nel calcolo dei gruppi: perché il confronto con essa costituisce una verifica indipendente?',
            'Una silhouette media più alta con due gruppi che con tre: che cosa suggerisce sulla struttura dei dati?',
        ],
        stages=[
            dict(title='Scegliere e preparare le variabili', blocks=[0],
                 explanation='Il codice seleziona le colonne numeriche, verifica l’assenza di valori mancanti e la positività delle variabili da trasformare, applica i logaritmi decimali quando la preparazione è logaritmica e poi centra le colonne con scale; la divisione per la deviazione standard avviene in tutte le preparazioni tranne quella dei valori originali. La colonna classe resta fuori dalla matrice.',
                 observe='Con i parametri iniziali entrano nell’analisi [[v0|Campioni]] campioni e [[v0|Variabili usate]] variabili.'),
            dict(title='Calcolare le componenti principali', blocks=[1],
                 explanation='prcomp ruota la matrice preparata sulle direzioni di massima varianza: rotation contiene i pesi delle variabili, x le coordinate dei campioni, sdev le deviazioni standard delle componenti. Il segno di ogni componente è arbitrario, per cui il codice lo fissa rendendo positivo il peso maggiore in valore assoluto; quota converte le varianze in percentuali.',
                 observe='La prima componente spiega il [[v0|Varianza di PC1 [%]]]% della varianza e la variabile con il peso maggiore è [[v0|Variabile principale di PC1]], con peso [[v0|Peso della variabile principale di PC1]].'),
            dict(title='Formare i gruppi', blocks=[2],
                 explanation='kmeans cerca k centri che minimizzano la somma dei quadrati delle distanze dei campioni dal proprio centro; con nstart = 25 ripete la ricerca da 25 partenze casuali e conserva la soluzione migliore. hclust con method = "ward.D2" unisce a ogni passo i due gruppi la cui fusione aumenta meno la varianza interna, e cutree taglia l’albero in k gruppi. I gruppi vengono numerati nell’ordine della loro coordinata media sulla prima componente.',
                 observe='I gruppi contengono [[v0|Numerosità dei gruppi]] campioni.'),
            dict(title='Misurare separazione e accordo', blocks=[3],
                 explanation='Per ogni campione la silhouette confronta la distanza media dai campioni del proprio gruppo con quella dal gruppo più vicino. L’indice di Rand corretto conta le coppie di campioni che le due classificazioni trattano allo stesso modo, nello stesso gruppo o in gruppi diversi, e sottrae il valore atteso per una ripartizione casuale: vale 1 per un accordo perfetto e circa 0 per un accordo pari al caso.',
                 observe='La silhouette media vale [[v0|Silhouette media]] e l’indice di Rand corretto [[v0|Indice di Rand corretto]].'),
            dict(title='Riassumere i risultati', blocks=[4],
                 explanation='metric raccoglie le quote di varianza, il numero di componenti necessario per l’80% della varianza, le variabili dominanti delle prime due componenti, la numerosità dei gruppi e le due misure di qualità. La tabella data conserva per ogni campione la classe, le prime due coordinate, il gruppo e la silhouette.',
                 observe='Per raggiungere l’80% della varianza servono [[v0|Componenti per l’80% della varianza]] componenti.'),
            dict(title='Rappresentare componenti, gruppi e profili', blocks=[5],
                 explanation='Il primo grafico riporta i campioni nel piano delle prime due componenti, con il colore del gruppo e la forma della classe; le frecce indicano il peso di ciascuna variabile, e variabili con frecce parallele sono correlate. Il secondo incrocia classi e gruppi. Il terzo descrive ciascun gruppo con la media standardizzata delle variabili, per leggere che cosa distingue un gruppo dagli altri.',
                 observe='Le frecce delle variabili correlate puntano nella stessa direzione; la tabella mostra quali classi si ripartiscono fra più gruppi.'),
        ],
        interpretation=[
            'Con i valori originali soltanto centrati la prima componente spiega il [[v2|Varianza di PC1 [%]]]% della varianza ed è dominata da [[v2|Variabile principale di PC1]], la variabile con la varianza numerica maggiore nelle sue unità di misura: in questa preparazione la direzione principale riflette le unità scelte, mentre la struttura dei campioni resta nascosta. L’indice di Rand corretto scende a [[v2|Indice di Rand corretto]].',
        ],
        alternatives=[
            'L’analisi fattoriale, con factanal, rappresenta le correlazioni con pochi fattori comuni più una varianza specifica di ciascuna variabile; le componenti principali descrivono la varianza totale, errori di misura compresi.',
            'I modelli di miscela gaussiana, per esempio con il pacchetto mclust, stimano forma e numerosità dei gruppi e confrontano numeri di gruppi diversi con il criterio BIC.',
            'Per concentrazioni che sommano a un totale, la trasformazione centrata dei log-rapporti del capitolo M17 rimuove il vincolo della somma prima dell’analisi.',
        ],
        pitfalls=[
            'Applicare le componenti principali a variabili nelle unità originali fa dipendere il risultato dalle unità di misura.',
            'Il segno di una componente è arbitrario: hanno significato soltanto i segni relativi dei pesi.',
            'k-medie restituisce sempre il numero di gruppi richiesto, anche in dati privi di gruppi; la silhouette e il confronto con informazioni indipendenti ne verificano la consistenza.',
            'Scegliere il numero di gruppi che massimizza l’accordo con la classificazione nota rende circolare il confronto.',
        ],
    ),
)

WORLDS = {
    'M08-f': dict(
        planet='Ione f', family='swamp', seed=8061,
        title='Chimica delle acque nelle torbiere di Ione f',
        question='La chimica dell’acqua interstiziale distingue le torbiere alte dalle torbiere basse povere e ricche, riconosciute sul terreno dalla vegetazione?',
        narrative=[
            'Le pianure umide di Ione f ospitano torbiere di tre tipi, riconosciuti sul terreno dalla vegetazione dominante: torbiere alte, alimentate soltanto dalle precipitazioni, e torbiere basse povere e ricche, raggiunte da acque sotterranee che hanno attraversato il substrato minerale. Sulla Terra E. Gorham e J. A. Janssens trovarono in 440 rilievi di cinque regioni del Nord America una distribuzione bimodale del pH delle acque superficiali, con moda fra 4,01 e 4,25 nelle torbiere alte a sfagni e fra 6,76 e 7,00 nelle torbiere basse a muschi bruni.',
            'Il campione sintetico contiene 72 prelievi di acqua interstiziale, 24 per tipo, con pH, conducibilità corretta, calcio, magnesio, carbonio organico disciolto, potassio e fosforo totale. Nel generatore le prime cinque variabili seguono un unico gradiente dal tipo povero al tipo ricco, lungo il quale torbiere alte e basse povere si sovrappongono in parte; potassio e fosforo variano lungo un secondo fattore indipendente dal tipo, come le fluttuazioni stagionali dei nutrienti.',
            'D. H. Vitt e W.-L. Chee osservarono in 23 torbiere basse dell’Alberta che pH, calcio, magnesio e conducibilità separano chiaramente i tipi, mentre azoto e fosforo li distinguono meno. L’indagine verifica se un raggruppamento privo di etichette ritrova i tre tipi e quali variabili ne migliorano il riconoscimento.',
        ],
        steps=[
            'Identifica le variabili che pesano sulla prima e sulla seconda componente.',
            'Confronta i gruppi di k-medie con i tipi di torbiera, con tutte le variabili e senza potassio e fosforo.',
            'Confronta la silhouette media con due e con tre gruppi.',
        ],
        limitations=['Campione sintetico: i prelievi sono indipendenti, mentre nelle torbiere reali la chimica dell’acqua interstiziale varia con la profondità e nel corso della stagione, come documentato da Griffiths e colleghi nel Minnesota.'],
        sources=[
            dict(label='Gorham e Janssens 1992 · pH delle acque e briofite di torbiere alte e basse', url='https://doi.org/10.5586/asbp.1992.001'),
            dict(label='Vitt e Chee 1990 · Vegetazione e chimica delle acque nelle torbiere basse dell’Alberta', url='https://doi.org/10.1007/BF00032163'),
            dict(label='Griffiths e colleghi 2019 · Chimica dell’acqua interstiziale lungo il gradiente fra torbiere alte e basse', url='https://doi.org/10.1016/j.scitotenv.2019.134152'),
        ],
        names=dict(oggetti='Prelievi di acqua interstiziale', classe_def='tipo di torbiera riconosciuto dalla vegetazione',
                   tutte=q('pH', 'conducibilita_uScm', 'Ca_mgL', 'Mg_mgL', 'DOC_mgL', 'K_mgL', 'P_ugL'),
                   ridotte=q('pH', 'conducibilita_uScm', 'Ca_mgL', 'Mg_mgL', 'DOC_mgL'),
                   logvars=q('conducibilita_uScm', 'Ca_mgL', 'Mg_mgL', 'DOC_mgL', 'K_mgL', 'P_ugL'),
                   ridotte_label='Senza potassio e fosforo', classi_del='dei tipi di torbiera',
                   titolo1='Chimica delle torbiere nel piano delle componenti'),
        control_values=dict(k=dict(value=3)),
        variants=[dict(k=2)],
        observe={'5': 'Pesi positivi di pH, conducibilità, calcio e magnesio e peso negativo del carbonio organico disegnano la prima componente; potassio e fosforo, quasi perpendicolari, formano la seconda. Tutte le torbiere basse ricche occupano un solo gruppo, mentre torbiere alte e basse povere si ripartiscono fra i due gruppi rimanenti.'},
        interpretation=[
            'La prima componente, con il [[v0|Varianza di PC1 [%]]]% della varianza, è il gradiente dalle torbiere povere alle ricche: pH, conducibilità, calcio e magnesio crescono insieme e il carbonio organico disciolto diminuisce. La seconda, dominata da [[v0|Variabile principale di PC2]] con il potassio quasi alla pari, descrive i nutrienti, indipendenti dal tipo. Con tre gruppi le 24 torbiere basse ricche formano un gruppo a sé, mentre 12 delle 48 torbiere alte e basse povere cadono nel gruppo dell’altro tipo, e l’indice di Rand corretto vale [[v0|Indice di Rand corretto]]. Togliendo potassio e fosforo l’indice sale a [[v1|Indice di Rand corretto]], in accordo con l’osservazione di Vitt e Chee sui nutrienti.',
            'Con due gruppi la silhouette media passa da [[v0|Silhouette media]] a [[v3|Silhouette media]]: la separazione più netta dei dati isola le torbiere basse ricche dalle altre. Griffiths e colleghi trovarono nel Minnesota una chimica dell’acqua interstiziale simile nelle torbiere alte e nelle basse povere, e ben distinta nelle basse ricche; nel campione di Ione f la vegetazione distingue tre tipi che la chimica separa soltanto in parte.',
        ],
        gen=dict(prefisso='T', gruppi=['torbiera alta', 'torbiera bassa povera', 'torbiera bassa ricca'], n=[24, 24, 24],
                 centro=[0, 0.8, 2.6], sd_g=[0.3, 0.35, 0.4],
                 variabili=[
                     dict(nome='pH', a=4.1, b=1.08, c=0, s=0.25, log=False, cifre=2),
                     dict(nome='conducibilita_uScm', a=1.5, b=0.38, c=0, s=0.12, log=True, cifre=3),
                     dict(nome='Ca_mgL', a=0, b=0.57, c=0, s=0.18, log=True, cifre=3),
                     dict(nome='Mg_mgL', a=-0.4, b=0.5, c=0, s=0.18, log=True, cifre=3),
                     dict(nome='DOC_mgL', a=1.78, b=-0.14, c=0.05, s=0.12, log=True, cifre=3),
                     dict(nome='K_mgL', a=-0.25, b=0.02, c=0.18, s=0.1, log=True, cifre=3),
                     dict(nome='P_ugL', a=1.3, b=0, c=0.2, s=0.12, log=True, cifre=3)]),
        columns=dict(campione='identificativo del prelievo', classe='tipo di torbiera riconosciuto sul terreno dalla vegetazione',
                     pH='pH dell’acqua interstiziale', conducibilita_uScm='conducibilità elettrica corretta per gli ioni idrogeno, µS/cm',
                     Ca_mgL='calcio disciolto, mg/L', Mg_mgL='magnesio disciolto, mg/L', DOC_mgL='carbonio organico disciolto, mg/L',
                     K_mgL='potassio disciolto, mg/L', P_ugL='fosforo totale, µg/L'),
        dataset='Campione sintetico di 72 prelievi di acqua interstiziale da torbiere di tre tipi',
        processing=['Posizione g lungo il gradiente povero-ricco normale, con media 0, 0,8 e 2,6 e deviazione standard 0,3, 0,35 e 0,4 per torbiere alte, basse povere e basse ricche.',
                    'pH = 4,1 + 1,08 g; logaritmi di conducibilità, calcio, magnesio e carbonio organico lineari in g, con errori normali.',
                    'Potassio e fosforo lognormali, legati a un secondo fattore normale indipendente dal tipo.'],
        limits=['Nessuna variazione con la profondità o con la stagione; nessun errore analitico distinto dalla variabilità naturale.'],
    ),
    'M08-b': dict(
        planet='Ione b', family='temperate', seed=8021,
        title='Sedimenti fluviali e substrato dei bacini di Ione b',
        question='La geochimica dei sedimenti dei torrenti riconosce il substrato roccioso dei bacini, e quale ruolo hanno i campioni prelevati a valle di vecchie miniere?',
        narrative=[
            'Nelle colline temperate di Ione b i torrenti drenano bacini impostati su graniti, arenarie quarzose e basalti. Il sedimento fine di un torrente mescola i prodotti dell’erosione dell’intero bacino a monte, per cui la sua composizione riassume quella delle rocce affioranti: con i dati del progetto G-BASE del Servizio geologico britannico, C. Kirkwood e colleghi hanno mostrato che nel sud-ovest dell’Inghilterra le variazioni geochimiche dei sedimenti fluviali seguono da vicino quelle della carta geologica.',
            'Il campione sintetico riporta 76 sedimenti con le concentrazioni in ppm di cromo, nichel, vanadio, rubidio, uranio, zirconio, piombo e zinco, e il substrato del bacino letto sulla carta. Nel generatore i basalti arricchiscono il sedimento di cromo, nichel e vanadio, i graniti di rubidio e uranio, le arenarie di zirconio. Alcuni torrenti scorrono a valle di miniere di piombo e zinco abbandonate, come il Twymyn nel Galles centrale, dove P. Byrne e colleghi hanno misurato concentrazioni elevate di metalli nei sedimenti a valle della miniera di Dylife.',
            'C. Reimann ha osservato che nei dati geochimici regionali i valori anomali provengono spesso da una seconda distribuzione, come una sorgente di contaminazione, e costituiscono l’informazione da cercare. L’indagine verifica se i gruppi trovati senza etichette corrispondono ai substrati e quale posto occupano i campioni contaminati.',
        ],
        steps=[
            'Associa ciascuna delle prime due componenti a un processo geologico attraverso i pesi delle variabili.',
            'Confronta i gruppi con i substrati usando tre e quattro gruppi.',
            'Ripeti l’analisi senza piombo e zinco e confronta l’indice di Rand corretto.',
        ],
        limitations=['Campione sintetico: ogni bacino ha un solo substrato, mentre i bacini reali drenano spesso più unità geologiche e il sedimento ne mescola i contributi.'],
        sources=[
            dict(label='Kirkwood e colleghi 2016 · Geochimica dei sedimenti fluviali e geologia del sud-ovest dell’Inghilterra', url='https://doi.org/10.1016/j.gexplo.2016.01.010'),
            dict(label='Byrne, Reid e Wood 2010 · Sedimenti dei torrenti che drenano miniere di piombo e zinco nel Galles', url='https://doi.org/10.1007/s11368-009-0183-9'),
            dict(label='Reimann · Background and threshold value, Jahrbuch der Geologischen Bundesanstalt', url='https://opac.geologie.ac.at/ais312/dokumente/JB1471_243_A.pdf'),
        ],
        names=dict(oggetti='Sedimenti fluviali', classe_def='substrato del bacino letto sulla carta geologica',
                   tutte=q('Cr_ppm', 'Ni_ppm', 'V_ppm', 'Rb_ppm', 'U_ppm', 'Zr_ppm', 'Pb_ppm', 'Zn_ppm'),
                   ridotte=q('Cr_ppm', 'Ni_ppm', 'V_ppm', 'Rb_ppm', 'U_ppm', 'Zr_ppm'),
                   logvars=q('Cr_ppm', 'Ni_ppm', 'V_ppm', 'Rb_ppm', 'U_ppm', 'Zr_ppm', 'Pb_ppm', 'Zn_ppm'),
                   ridotte_label='Senza piombo e zinco', classi_del='dei substrati',
                   titolo1='Sedimenti fluviali nel piano delle componenti'),
        control_values=dict(k=dict(value=3)),
        variants=[dict(k=4)],
        observe={'5': 'Le frecce di cromo, nichel e vanadio puntano in verso opposto a quelle di rubidio e uranio lungo la prima componente; piombo e zinco salgono lungo la seconda, dove pochi campioni si staccano nettamente dagli altri. Il gruppo di quei campioni contiene substrati diversi.'},
        interpretation=[
            'La prima componente, con il [[v0|Varianza di PC1 [%]]]% della varianza, oppone cromo, nichel e vanadio a rubidio e uranio: è l’asse fra substrato basaltico e granitico. La seconda raccoglie piombo e zinco ed è determinata dai sedimenti a valle delle miniere. Con tre gruppi questi campioni formano un gruppo proprio, che mescola substrati diversi, mentre graniti e arenarie confluiscono in un unico gruppo: l’indice di Rand corretto vale [[v0|Indice di Rand corretto]].',
            'Con quattro gruppi i campioni contaminati occupano il gruppo aggiunto, graniti e arenarie si separano e l’indice sale a [[v3|Indice di Rand corretto]]; senza piombo e zinco raggiunge [[v1|Indice di Rand corretto]] con tre gruppi. Le due analisi rispondono a domande distinte: il substrato emerge dagli elementi litologici, la contaminazione dalla seconda componente, e i campioni anomali segnalano un processo da interpretare.',
        ],
        gen=dict(prefisso='S', gruppi=['granito', 'arenaria', 'basalto'], n=[26, 28, 22], centro=[0, 0.6, 2], sd_g=[0.2, 0.25, 0.25],
                 anomali=0.12, salto_min=8, salto_max=14,
                 variabili=[
                     dict(nome='Cr_ppm', a=1.4, b=0.5, c=0, s=0.12, log=True, cifre=3, gruppo=[0, -0.25, 0]),
                     dict(nome='Ni_ppm', a=0.9, b=0.6, c=0, s=0.14, log=True, cifre=3, gruppo=[0, -0.3, 0]),
                     dict(nome='V_ppm', a=1.5, b=0.4, c=0, s=0.1, log=True, cifre=3, gruppo=[0, -0.2, 0]),
                     dict(nome='Rb_ppm', a=2.3, b=-0.5, c=0, s=0.1, log=True, cifre=3, gruppo=[0, -0.3, 0]),
                     dict(nome='U_ppm', a=0.9, b=-0.5, c=0, s=0.14, log=True, cifre=2, gruppo=[0, -0.3, 0]),
                     dict(nome='Zr_ppm', a=2.4, b=-0.1, c=0, s=0.1, log=True, cifre=3, gruppo=[0, 0.35, 0]),
                     dict(nome='Pb_ppm', a=1.4, b=-0.1, c=0.12, s=0.1, log=True, cifre=3),
                     dict(nome='Zn_ppm', a=1.85, b=0.05, c=0.1, s=0.08, log=True, cifre=3)]),
        columns=dict(campione='identificativo del sedimento', classe='substrato del bacino secondo la carta geologica',
                     Cr_ppm='cromo, ppm', Ni_ppm='nichel, ppm', V_ppm='vanadio, ppm', Rb_ppm='rubidio, ppm', U_ppm='uranio, ppm',
                     Zr_ppm='zirconio, ppm', Pb_ppm='piombo, ppm', Zn_ppm='zinco, ppm'),
        dataset='Campione sintetico di 76 sedimenti fluviali da bacini su tre substrati',
        processing=['Posizione g lungo l’asse da felsico a mafico normale, con media 0, 0,6 e 2 per granito, arenaria e basalto.',
                    'Logaritmi delle concentrazioni lineari in g, con scarti propri delle arenarie: zirconio più alto, gli altri elementi più bassi.',
                    'Ogni sedimento ha probabilità 0,12 di ricevere uno spostamento del fattore di contaminazione, che moltiplica il piombo per un fattore fra 9 e 48 e lo zinco per un fattore fra 6 e 25.'],
        limits=['Un solo substrato per bacino; nessuna diluizione lungo la rete di drenaggio; nessun effetto della granulometria.'],
    ),
    'M08-e': dict(
        planet='Ione e', family='plains', seed=8051,
        title='Morfometria dei bacini idrografici di Ione e',
        question='Le misure morfometriche dei bacini delle pianure di Ione e distinguono i bacini impostati su argille da quelli impostati su sabbie e ghiaie?',
        narrative=[
            'Le pianure di Ione e sono incise da reti di drenaggio impostate su due substrati: argille lacustri poco permeabili e sabbie e ghiaie permeabili. C. W. Carlston mostrò nel 1963, con il modello di falda di C. E. Jacob, che la trasmissività del substrato è inversamente proporzionale al quadrato della densità di drenaggio: a parità di ricarica, un substrato più permeabile sostiene una rete di canali meno densa.',
            'Il campione sintetico descrive 64 bacini con area, lunghezza, rilievo, densità di drenaggio, frequenza delle aste, integrale ipsometrico e rapporto di circolarità. Nel generatore la densità di drenaggio mediana sulle argille è circa 2,4 volte quella sulle sabbie, la frequenza delle aste vale circa 0,69 volte il quadrato della densità, come nella relazione di M. A. Melton, e la lunghezza cresce con l’area elevata a 0,6, come nella legge di J. T. Hack.',
            'A. N. Strahler raccomandò nel 1957 di confrontare i bacini con rapporti adimensionali, indipendenti dalla scala. Area, lunghezza e rilievo descrivono la dimensione del bacino, che nel generatore non dipende dal substrato: l’indagine verifica quale delle due informazioni, dimensione o substrato, governa le componenti principali e i gruppi.',
        ],
        steps=[
            'Identifica le variabili che pesano sulla prima componente e quelle che pesano sulla seconda.',
            'Confronta i due gruppi di k-medie con i substrati, con tutte le variabili e senza area, lunghezza e rilievo.',
            'Confronta k-medie e legame di Ward sulle sole misure indipendenti dalla dimensione.',
        ],
        limitations=['Campione sintetico: clima e ricarica sono uniformi, mentre la densità di drenaggio dei bacini reali dipende anche dalle precipitazioni e dalla vegetazione.'],
        sources=[
            dict(label='Carlston 1963 · Drainage density and streamflow, USGS PP 422-C', url='https://doi.org/10.3133/pp422C'),
            dict(label='Melton 1958 · Proprietà geometriche dei sistemi di drenaggio maturi, J. Geol. 66', url='https://doi.org/10.1086/626481'),
            dict(label='Hack 1957 · Studi dei profili longitudinali dei corsi d’acqua, USGS PP 294-B', url='https://doi.org/10.3133/pp294B'),
            dict(label='Strahler 1957 · Quantitative analysis of watershed geomorphology', url='https://doi.org/10.1029/TR038i006p00913'),
        ],
        names=dict(oggetti='Bacini idrografici', classe_def='substrato del bacino letto sulla carta geologica',
                   tutte=q('area_km2', 'lunghezza_km', 'rilievo_m', 'densita_drenaggio', 'frequenza_aste', 'integrale_ipsometrico', 'circolarita'),
                   ridotte=q('densita_drenaggio', 'frequenza_aste', 'integrale_ipsometrico', 'circolarita'),
                   logvars=q('area_km2', 'lunghezza_km', 'rilievo_m', 'densita_drenaggio', 'frequenza_aste'),
                   ridotte_label='Senza area, lunghezza e rilievo', classi_del='dei substrati',
                   titolo1='Bacini idrografici nel piano delle componenti'),
        control_values=dict(k=dict(value=2)),
        variants=[dict(variabili='ridotte', metodo='ward')],
        observe={'5': 'Area, lunghezza e rilievo puntano lungo la prima componente, densità di drenaggio e frequenza delle aste lungo la seconda. I due gruppi di k-medie si dividono lungo la prima componente, e la tabella mostra argille e sabbie ripartite in modo simile fra i due gruppi.'},
        interpretation=[
            'La prima componente, con il [[v0|Varianza di PC1 [%]]]% della varianza, è dominata da area, lunghezza e rilievo, con la circolarità in verso opposto: descrive la dimensione dei bacini, che varia con continuità e indipendentemente dal substrato. Densità di drenaggio e frequenza delle aste definiscono la seconda componente. Con tutte le variabili k-medie separa i bacini grandi dai piccoli e l’indice di Rand corretto vale [[v0|Indice di Rand corretto]], un accordo pari a quello del caso.',
            'Senza le misure di dimensione la stessa procedura ritrova i due substrati, con indice di Rand corretto [[v1|Indice di Rand corretto]]; il legame di Ward sulle stesse variabili raggiunge [[v3|Indice di Rand corretto]]. La prima componente descrive la direzione di massima varianza, che in questo campione corrisponde alla dimensione dei bacini: l’informazione sul substrato si trova nella seconda, come suggeriscono i rapporti indipendenti dalla scala di Strahler.',
        ],
        gen=dict(prefisso='B', gruppi=['argille lacustri', 'sabbie e ghiaie'], n=[32, 32], centro=[1, 0], sd_g=[0.25, 0.25],
                 variabili=[
                     dict(nome='area_km2', a=1.6, b=0, c=0.5, s=0.04, log=True, cifre=3),
                     dict(nome='lunghezza_km', a=1.06, b=0, c=0.3, s=0.04, log=True, cifre=3),
                     dict(nome='rilievo_m', a=1.75, b=0, c=0.15, s=0.08, log=True, cifre=3),
                     dict(nome='densita_drenaggio', a=-0.05, b=0.38, c=0, s=0.07, log=True, cifre=3),
                     dict(nome='frequenza_aste', a=-0.26, b=0.76, c=0, s=0.1, log=True, cifre=3),
                     dict(nome='integrale_ipsometrico', a=0.45, b=0, c=0, s=0.06, log=False, cifre=3),
                     dict(nome='circolarita', a=0.45, b=0, c=-0.04, s=0.07, log=False, cifre=3)]),
        columns=dict(campione='identificativo del bacino', classe='substrato prevalente secondo la carta geologica',
                     area_km2='area del bacino, km²', lunghezza_km='lunghezza del bacino lungo l’asta principale, km',
                     rilievo_m='differenza fra quota massima e quota della sezione di chiusura, m',
                     densita_drenaggio='lunghezza totale dei canali per unità di area, km/km²',
                     frequenza_aste='numero di aste per unità di area, 1/km²',
                     integrale_ipsometrico='integrale della curva ipsometrica, adimensionale',
                     circolarita='rapporto fra l’area e quella del cerchio con lo stesso perimetro, adimensionale'),
        dataset='Campione sintetico di 64 bacini idrografici su argille e su sabbie e ghiaie',
        processing=['Dimensione: fattore normale h indipendente dal substrato; log10 dell’area = 1,6 + 0,5 h e lunghezza = 1,26 A^0,6 km.',
                    'Substrato: g normale con media 1 per le argille e 0 per le sabbie; log10 della densità di drenaggio = −0,05 + 0,38 g e frequenza = 0,69 D² circa.',
                    'Integrale ipsometrico e circolarità normali, la circolarità lievemente decrescente con la dimensione.'],
        limits=['Nessuna dipendenza dal clima o dalla vegetazione; bacini indipendenti, senza annidamento fra bacini e sottobacini.'],
    ),
}
