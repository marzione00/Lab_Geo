# M16 · Classificazione: logistica, k vicini e alberi, validazione casuale e per blocchi spaziali, soglia e AUC.
CODE = r"""# {{campione}}: coordinate in km, blocco spaziale, classe osservata e variabili esplicative.
# La classe positiva è {{pos}}; ogni blocco forma un gruppo della validazione spaziale.
d <- observations
v <- c({{variabili}})
stopifnot(all(c("x_km", "y_km", "blocco", "classe", v) %in% names(d)),
          all(d$classe %in% c("{{neg}}", "{{pos}}")), !anyNA(d[v]))
y <- as.integer(d$classe == "{{pos}}")
X <- as.matrix(d[v])
nb <- length(unique(d$blocco))

# Modelli: regressione logistica, k vicini più prossimi e albero di classificazione (cart_fit, helper del
# laboratorio). Media e deviazione standard per la standardizzazione vengono dal solo insieme di stima.
adatta <- function(Xs, ys, Xt) {
  if (p$scala == "standard") {
    m <- colMeans(Xs)
    s <- apply(Xs, 2, sd)
    Xs <- scale(Xs, m, s)
    Xt <- scale(Xt, m, s)
  }
  if (p$modello == "logistica") {
    b <- glm.fit(cbind(1, Xs), ys, family = binomial())$coefficients
    return(plogis(drop(cbind(1, Xt) %*% b)))
  }
  if (startsWith(p$modello, "knn")) {
    k <- as.integer(sub("knn", "", p$modello))
    D <- outer(rowSums(Xt^2), rowSums(Xs^2), "+") - 2 * Xt %*% t(Xs)
    return(apply(D, 1, function(r) mean(ys[order(r)[seq_len(k)]])))
  }
  cart_predict(cart_fit(Xs, ys, depth = as.integer(sub("albero", "", p$modello)), minleaf = 5), Xt)
}

# Validazione incrociata con gruppi casuali e con i blocchi spaziali, lo stesso numero di gruppi; stima sul
# campione intero. Le metriche a soglia usano p$soglia; AUC e punteggio di Brier usano le probabilità.
valida <- function(gruppi) {
  prob <- numeric(length(y))
  for (g in unique(gruppi)) {
    t <- gruppi == g
    prob[t] <- adatta(X[!t, , drop = FALSE], y[!t], X[t, , drop = FALSE])
  }
  prob
}
casuale <- sample(rep(seq_len(nb), length.out = nrow(d)))
P <- list(stima = adatta(X, y, X), casuale = valida(casuale), spaziale = valida(d$blocco))
prob <- P[[p$validazione]]
bilanciata <- function(pr) 100 * (mean(pr[y == 1] >= p$soglia) + mean(pr[y == 0] < p$soglia)) / 2
auc <- function(pr) (sum(rank(pr)[y == 1]) - sum(y) * (sum(y) + 1) / 2) / (sum(y) * sum(1 - y))
classe <- prob >= p$soglia
metrics <- metric(
  "Siti" = nrow(d),
  "Prevalenza di {{pos}} [%]" = f(100 * mean(y)),
  "Gruppi di validazione" = nb,
  "Accuratezza [%]" = f(100 * mean(classe == (y == 1))),
  "Accuratezza bilanciata [%]" = f(bilanciata(prob)),
  "Sensibilità [%]" = f(100 * mean(classe[y == 1])),
  "Specificità [%]" = f(100 * mean(!classe[y == 0])),
  "AUC" = f(auc(prob)),
  "Punteggio di Brier" = f(mean((prob - y)^2)),
  "Accuratezza bilanciata sul campione di stima [%]" = f(bilanciata(P$stima)),
  "Accuratezza bilanciata con validazione casuale [%]" = f(bilanciata(P$casuale)),
  "Accuratezza bilanciata con validazione spaziale [%]" = f(bilanciata(P$spaziale)),
  "AUC con validazione casuale" = f(auc(P$casuale)),
  "AUC con validazione spaziale" = f(auc(P$spaziale))
)
data <- data.frame(d[c("sito", "x_km", "y_km", "blocco", "classe")], probabilita = round(prob, 4),
                   esito = ifelse(classe == (y == 1), "Corretto", "Errato"))

# Mappa degli esiti nella validazione scelta con i numeri dei blocchi; curve ROC sul campione di stima e
# nelle due validazioni; probabilità previste per le due classi con la soglia.
centri <- aggregate(cbind(x_km, y_km) ~ blocco, data = d, FUN = mean)
g1 <- ggplot(data, aes(x_km, y_km)) +
  geom_text(data = centri, aes(label = blocco), colour = "grey75", size = 9, fontface = "bold") +
  geom_point(aes(colour = esito, shape = classe), size = 2.2) +
  scale_colour_manual(values = c("Corretto" = col_geo[1], "Errato" = col_geo[2])) + coord_equal() +
  labs(title = "Esiti della classificazione",
       subtitle = paste("Validazione", p$validazione, "· numeri: blocchi"), x = "Est [km]", y = "Nord [km]")
roc <- do.call(rbind, lapply(names(P), function(nm) {
  s <- sort(unique(c(-Inf, P[[nm]], Inf)), decreasing = TRUE)
  data.frame(curva = nm, fpr = sapply(s, function(t) mean(P[[nm]][y == 0] >= t)),
             tpr = sapply(s, function(t) mean(P[[nm]][y == 1] >= t)))
}))
roc$curva <- factor(roc$curva, c("stima", "casuale", "spaziale"),
                    c("Campione di stima", "Validazione casuale", "Validazione spaziale"))
g2 <- ggplot(roc, aes(fpr, tpr, colour = curva)) + geom_abline(colour = "grey70") + geom_path(linewidth = 1) +
  scale_colour_manual(values = c("#122D3B", col_geo[1], col_geo[2])) + coord_equal() +
  labs(title = "Curve ROC", subtitle = paste("Modello", p$modello), x = "Falsi positivi [frazione]",
       y = "Veri positivi [frazione]")
g3 <- ggplot(data, aes(probabilita, fill = classe)) +
  geom_histogram(breaks = seq(0, 1, 0.05), position = "identity", alpha = 0.55, colour = NA) +
  geom_vline(xintercept = p$soglia, linetype = "dashed", colour = "grey40") +
  scale_fill_manual(values = setNames(col_geo[1:2], c("{{neg}}", "{{pos}}"))) +
  labs(title = "Probabilità previste", subtitle = paste("Validazione", p$validazione, "· tratteggio: soglia"),
       x = "Probabilità di {{pos}}", y = "Siti")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M16',
    prerequisites=['M07', 'M16'],
    preparation='Regressione logistica, distanze euclidee, alberi di classificazione, matrice di confusione, validazione incrociata.',
    formula=r'\begin{gathered}\hat p(\mathbf x)=\dfrac{1}{1+e^{-(\beta_0+\boldsymbol\beta^{\top}\mathbf x)}},\qquad \hat p_k(\mathbf x)=\dfrac{1}{k}\sum_{i\in N_k(\mathbf x)}y_i\\ \mathrm{AB}=\dfrac{1}{2}\left(\dfrac{VP}{VP+FN}+\dfrac{VN}{VN+FP}\right),\qquad \mathrm{AUC}=P\!\left(\hat p_{+}>\hat p_{-}\right)\end{gathered}',
    formulaExplanation='La regressione logistica stima la probabilità della classe positiva con la funzione logistica di una combinazione lineare delle variabili; il metodo dei k vicini usa la frazione di positivi fra i k siti di stima più vicini nello spazio delle variabili, N_k(x); l’albero divide lo spazio con soglie sulle singole variabili. L’accuratezza bilanciata AB media sensibilità e specificità alla soglia scelta, con VP, FN, VN e FP veri positivi, falsi negativi, veri negativi e falsi positivi. L’AUC è la probabilità che un sito positivo riceva una probabilità prevista più alta di un sito negativo, e prescinde dalla soglia.',
    controls=[
        dict(key='modello', type='select', label='Modello', value='logistica',
             options=[dict(value='logistica', label='Regressione logistica'), dict(value='knn1', label='k vicini, k = 1'),
                      dict(value='knn15', label='k vicini, k = 15'), dict(value='albero2', label='Albero di profondità 2'),
                      dict(value='albero4', label='Albero di profondità 4')]),
        dict(key='validazione', type='select', label='Gruppi della validazione incrociata', value='casuale',
             options=[dict(value='casuale', label='Gruppi casuali'), dict(value='spaziale', label='Blocchi spaziali')]),
        dict(key='scala', type='select', label='Scala delle variabili', value='standard',
             options=[dict(value='standard', label='Standardizzate sui dati di stima'), dict(value='originali', label='Unità originali')]),
        dict(key='soglia', type='number', label='Soglia di probabilità per la classe {{pos}}', value=0.5, min=0.05, max=0.95, step=0.05),
    ],
    code=CODE,
    limitations=[
        'I blocchi sono quadrati fissi: se la dipendenza spaziale dei dati si estende oltre il lato di un blocco, una parte di essa collega ancora siti di stima e di verifica.',
        'La validazione incrociata valuta il modello entro l’area campionata; la trasferibilità a regioni con condizioni diverse richiede dati indipendenti.',
        'Le probabilità dei k vicini e degli alberi sono frazioni di pochi siti e possono risultare mal calibrate.',
    ],
    sources=[
        dict(label='Roberts e colleghi 2017 · Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure, Ecography 40', url='https://doi.org/10.1111/ecog.02881'),
    ],
    reading='Con il modello [[p.modello]], la validazione [[p.validazione]] su [[Gruppi di validazione]] gruppi e la soglia [[p.soglia]], l’accuratezza vale [[Accuratezza [%]]]% e l’accuratezza bilanciata [[Accuratezza bilanciata [%]]]%, con sensibilità [[Sensibilità [%]]]% e specificità [[Specificità [%]]]%; prevalenza di {{pos}}: [[Prevalenza di {{pos}} [%]]]%. L’AUC vale [[AUC]] e il punteggio di Brier [[Punteggio di Brier]]. L’accuratezza bilanciata vale [[Accuratezza bilanciata sul campione di stima [%]]]% sul campione di stima, [[Accuratezza bilanciata con validazione casuale [%]]]% con gruppi casuali e [[Accuratezza bilanciata con validazione spaziale [%]]]% con blocchi spaziali; l’AUC vale [[AUC con validazione casuale]] con gruppi casuali e [[AUC con validazione spaziale]] con blocchi spaziali.',
    variants=[],
    seed_help='Il seme determina la ripartizione dei siti nei gruppi casuali della validazione.',
    guide=dict(
        introduction='Un classificatore va giudicato sui siti che non ha visto durante la stima. La soluzione confronta tre famiglie di modelli, valuta le previsioni con gruppi casuali e con blocchi spaziali, misura sensibilità, specificità, accuratezza bilanciata e AUC, e mostra quanto la valutazione sul campione di stima sopravvaluti la capacità predittiva.',
        hints=[
            'Quale accuratezza ottiene un classificatore che assegna sempre la classe più frequente?',
            'Perché un sito vicino ai siti di stima è più facile da prevedere di un sito in un blocco lontano?',
            'Come cambiano le distanze fra siti se una variabile è espressa in metri e un’altra con rapporti vicini a 1?',
        ],
        stages=[
            dict(title='Preparare classi e variabili', blocks=[0],
                 explanation='Il codice verifica colonne, classi ammesse e assenza di valori mancanti, codifica la classe {{pos}} come 1 e raccoglie le variabili esplicative in una matrice. Il numero di blocchi fissa anche il numero di gruppi casuali, per confrontare le due validazioni a parità di gruppi.',
                 observe='Con i parametri iniziali la validazione usa [[v0|Gruppi di validazione]] gruppi su [[v0|Siti]] siti.'),
            dict(title='Definire i modelli', blocks=[1],
                 explanation='adatta riceve i dati di stima e quelli da prevedere. La standardizzazione usa media e deviazione standard dei soli dati di stima, per evitare che i siti di verifica influenzino il modello. glm.fit stima la regressione logistica; per i k vicini le distanze al quadrato si ottengono con prodotti di matrici; cart_fit e cart_predict, funzioni del laboratorio, costruiscono e applicano l’albero con l’impurità di Gini e almeno 5 siti per foglia.',
                 observe='Sul campione di stima il modello iniziale raggiunge un’accuratezza bilanciata di [[v0|Accuratezza bilanciata sul campione di stima [%]]]%.'),
            dict(title='Validare e misurare', blocks=[2],
                 explanation='valida esclude a turno un gruppo, stima il modello sugli altri e prevede il gruppo escluso. sample assegna i siti a gruppi casuali, mentre i blocchi raggruppano siti vicini. bilanciata calcola la media di sensibilità e specificità alla soglia, auc usa i ranghi delle probabilità come la statistica di Mann-Whitney, e il punteggio di Brier è l’errore quadratico medio delle probabilità.',
                 observe='Con i parametri iniziali l’AUC vale [[v0|AUC]] e il punteggio di Brier [[v0|Punteggio di Brier]].'),
            dict(title='Rappresentare esiti, curve e probabilità', blocks=[3],
                 explanation='La mappa colora gli esiti della validazione scelta, con la forma che indica la classe osservata e i numeri dei blocchi. Le curve ROC riportano la frazione di veri positivi contro quella di falsi positivi al variare della soglia, per il campione di stima e per le due validazioni. L’istogramma mostra le probabilità previste nelle due classi e la soglia scelta.',
                 observe='Gli errori tendono a raggrupparsi nello spazio, e la curva della validazione spaziale resta sotto quella della validazione casuale.'),
        ],
        interpretation=[],
        alternatives=[
            'I pacchetti blockCV e spatialsample costruiscono blocchi spaziali e gruppi di validazione basati sulla distanza.',
            'Le foreste casuali, con i pacchetti ranger o randomForest, combinano molti alberi e riducono la varianza delle previsioni.',
            'La regressione logistica penalizzata, per esempio con glmnet, limita il sovradattamento quando le variabili sono numerose.',
        ],
        pitfalls=[
            'Valutare il modello sui siti usati per la stima: con un solo vicino ogni sito trova sé stesso, e l’accuratezza sul campione di stima risulta perfetta.',
            'Scegliere il modello con la validazione casuale quando le previsioni riguardano aree nuove.',
            'Giudicare un classificatore dall’accuratezza con classi sbilanciate: un modello che assegna sempre la classe più frequente può ottenere un’accuratezza simile a quella di un modello utile.',
        ],
    ),
)

COLS = dict(sito='identificativo del sito', x_km='coordinata est, km', y_km='coordinata nord, km', blocco='blocco spaziale, da 1 a 9')

WORLDS = {
    'M16-b': dict(
        planet='Talos b', family='ocean', seed=16021,
        title='I campi di noduli polimetallici della piana abissale di Talos b',
        question='Con quale affidabilità si prevede la presenza di noduli in aree non campionate del fondale di Talos b, e quale modello va scelto?',
        narrative=[
            'Una campagna su una piana abissale di Talos b ha fotografato il fondale in 250 stazioni distribuite in un quadrato di 60 km di lato, registrando la presenza o l’assenza di noduli polimetallici insieme a profondità, pendenza, velocità di sedimentazione e intensità della retrodiffusione acustica.',
            'Sulla Terra i noduli si trovano sulle piane abissali coperte di sedimento, fra circa 4000 e 6500 m di profondità, e i depositi di ferro e manganese si formano dove l’accumulo di sedimento è basso. Nel generatore la probabilità di noduli cresce con la retrodiffusione e diminuisce con sedimentazione e pendenza, e un campo latente, che nessuna variabile misura, li rende più frequenti in alcune zone.',
            'L’area è divisa in 9 blocchi di 20 km di lato. L’indagine confronta la validazione con gruppi casuali e quella per blocchi, che simula la previsione in un’area nuova, e verifica se le due scelgono lo stesso modello.',
        ],
        steps=[
            'Confronta l’accuratezza bilanciata della regressione logistica con gruppi casuali e con blocchi spaziali.',
            'Ripeti il confronto con 15 vicini e con l’albero di profondità 4.',
            'Individua il modello migliore secondo ciascuna validazione.',
        ],
        limitations=['Campione sintetico: la presenza di noduli è binaria, mentre i rilievi reali misurano anche l’abbondanza in chilogrammi per metro quadrato.'],
        sources=[
            dict(label='GEOMAR · Manganese nodules', url='https://www.geomar.de/en/research/marine-resources/mmr/mineral-resources-2-1-1'),
            dict(label='USGS · Ocean floor manganese deposits', url='https://www.usgs.gov/publications/ocean-floor-manganese-deposits'),
        ],
        names=dict(campione='Stazioni fotografiche del fondale', pos='noduli', neg='assenti',
                   variabili='"profondita_m", "pendenza_gradi", "sedimentazione_mm_ka", "retrodiffusione_db"'),
        variants=[dict(validazione='spaziale'), dict(modello='knn15'), dict(modello='knn15', validazione='spaziale'),
                  dict(modello='albero4'), dict(modello='albero4', validazione='spaziale')],
        observe={'3': 'Gli errori della validazione casuale si addensano in alcune zone, soprattutto nella parte settentrionale dell’area; le curve ROC del campione di stima e della validazione casuale quasi coincidono, e quella della validazione spaziale resta poco sotto. Le probabilità dei siti senza noduli si concentrano sotto 0,3, quelle dei siti con noduli vicino a 1, con un’ampia zona di sovrapposizione.'},
        interpretation=[
            'Con gruppi casuali la regressione logistica raggiunge un’accuratezza bilanciata di [[v0|Accuratezza bilanciata [%]]]% e un’AUC di [[v0|AUC]]; con blocchi spaziali scende a [[v1|Accuratezza bilanciata [%]]]% e [[v1|AUC]]. La perdita è piccola perché il modello usa relazioni valide in tutta l’area, mentre la parte del fenomeno dovuta al campo latente resta imprevedibile con entrambe le validazioni.',
            'Con gruppi casuali i 15 vicini risultano il modello migliore, con [[v2|Accuratezza bilanciata [%]]]% e AUC [[v2|AUC]]; con blocchi spaziali scendono a [[v3|Accuratezza bilanciata [%]]]% e [[v3|AUC]], sotto la regressione logistica. Le variabili del fondale variano in modo regolare nello spazio, per cui i vicini nello spazio delle variabili sono spesso stazioni vicine sul fondale: con gruppi casuali il modello sfrutta il campo latente attraverso i vicini geografici, un vantaggio che scompare in un blocco nuovo. L’albero di profondità 4 passa da [[v4|Accuratezza bilanciata [%]]]% a [[v5|Accuratezza bilanciata [%]]]%, con AUC da [[v4|AUC]] a [[v5|AUC]].',
            'Sul campione di stima i tre modelli raggiungono [[v0|Accuratezza bilanciata sul campione di stima [%]]]%, [[v2|Accuratezza bilanciata sul campione di stima [%]]]% e [[v4|Accuratezza bilanciata sul campione di stima [%]]]%: più il modello è flessibile, più la valutazione sui dati di stima si allontana da quella per blocchi. Le due validazioni scelgono modelli diversi, e soltanto quella per blocchi corrisponde alla domanda di prevedere i noduli in aree non campionate.',
        ],
        gen=dict(n=250, lato=60, blocchi=3, rilievi=14, prefisso='N', classi=['assenti', 'noduli'],
                 variabili=['profondita_m', 'pendenza_gradi', 'sedimentazione_mm_ka', 'retrodiffusione_db'], media=[4800, 4, 6, -28],
                 sd=[250, 1.2, 1.8, 3], cifre=[0, 1, 1, 1], scala=[10, 8, 10, 9], rumore=[0.05, 0.2, 0.1, 0.1], b=[0.3, -0.6, -1.2, 1.0],
                 b0=0, latente=2.5, scala_latente=8),
        columns=dict(COLS, blocco='blocco spaziale di 20 km di lato, da 1 a 9', classe='noduli oppure assenti', profondita_m='profondità, m',
                     pendenza_gradi='pendenza del fondale, gradi', sedimentazione_mm_ka='velocità di sedimentazione, mm per mille anni',
                     retrodiffusione_db='intensità della retrodiffusione acustica, dB'),
        dataset='Campione sintetico di 250 stazioni fotografiche su una piana abissale',
        processing=['Variabili standardizzate come somme di 14 rilievi gaussiani con scale da 8 a 10 km più rumore indipendente, poi riportate a medie e deviazioni standard dichiarate.',
                    'Logit della probabilità di noduli = 0,3 × profondità − 0,6 × pendenza − 1,2 × sedimentazione + 1,0 × retrodiffusione + 2,5 × campo latente con scala di 8 km, tutti standardizzati.',
                    'Blocchi spaziali: griglia di 3 × 3 quadrati di 20 km.'],
        limits=['Nessuna misura dell’abbondanza dei noduli, nessun errore di posizione delle stazioni.'],
    ),
    'M16-c': dict(
        planet='Talos c', family='forest', seed=16031,
        title='Le frane superficiali nei versanti boscati di Talos c',
        question='Quali celle dei versanti boscati di Talos c sono suscettibili di franare, e come cambia la valutazione del modello quando le frane sono poche?',
        narrative=[
            'Un inventario delle frane superficiali di un bacino boscato di Talos c, ottenuto da immagini aeree dopo un evento di pioggia intensa, segnala 33 frane fra 260 celle campionate in un quadrato di 40 km di lato. Per ogni cella sono disponibili pendenza, curvatura del profilo, area drenata e distanza dalla strada più vicina.',
            'A. Brenning ha confrontato metodi di classificazione per la suscettibilità da frana con una stima dell’errore che tiene conto dell’autocorrelazione spaziale, e ha osservato che, valutati fuori dall’area di stima, i metodi basati sugli alberi tendono a sovradattarsi ai dati.',
            'Nel generatore la probabilità di frana cresce con la pendenza e con l’area drenata, è maggiore dove la curvatura è negativa e diminuisce allontanandosi dalle strade. Con circa una cella su otto in frana, l’accuratezza va confrontata con quella di un modello che assegna sempre la classe stabile.',
        ],
        steps=[
            'Confronta l’accuratezza della regressione logistica con la frazione di celle stabili e leggi la sensibilità.',
            'Abbassa la soglia a 0,15 e confronta sensibilità, specificità e accuratezza bilanciata.',
            'Confronta l’albero di profondità 2 con validazione casuale e con validazione spaziale.',
        ],
        limitations=['Campione sintetico: l’inventario reale distingue di solito l’area di distacco dal corpo di frana, mentre qui ogni cella ha una sola etichetta.'],
        sources=[dict(label='Brenning 2005 · Spatial prediction models for landslide hazards: review, comparison and evaluation, NHESS 5', url='https://doi.org/10.5194/nhess-5-853-2005')],
        names=dict(campione='Celle dell’inventario delle frane', pos='frana', neg='stabile',
                   variabili='"pendenza_gradi", "curvatura", "area_drenata_log10", "distanza_strada_m"'),
        variants=[dict(soglia=0.15), dict(validazione='spaziale'), dict(soglia=0.15, validazione='spaziale'),
                  dict(modello='albero2'), dict(modello='albero2', validazione='spaziale')],
        observe={'3': 'Quasi tutti gli errori sono frane non riconosciute, disegnate come cerchi; le celle stabili hanno probabilità previste quasi tutte sotto 0,3, e soltanto una piccola parte delle frane supera la soglia di 0,5.'},
        interpretation=[
            'Con soglia 0,5 l’accuratezza della regressione logistica vale [[v0|Accuratezza [%]]]%, appena sopra l’87,3% di un modello che dichiara stabili tutte le celle, e la sensibilità vale [[v0|Sensibilità [%]]]%: due frane su tre sfuggono al modello. L’accuratezza premia la classe più frequente e nasconde questo difetto, che l’accuratezza bilanciata, [[v0|Accuratezza bilanciata [%]]]%, rende visibile.',
            'Con soglia 0,15, vicina alla prevalenza, la sensibilità sale a [[v1|Sensibilità [%]]]% e la specificità scende a [[v1|Specificità [%]]]%; l’accuratezza cala a [[v1|Accuratezza [%]]]%, mentre l’accuratezza bilanciata resta quasi uguale, [[v1|Accuratezza bilanciata [%]]]%, e l’AUC non cambia, perché prescinde dalla soglia. La soglia si sceglie confrontando il costo di una frana non segnalata con quello di un falso allarme. Con blocchi spaziali l’AUC scende da [[v0|AUC]] a [[v2|AUC]].',
            'L’albero di profondità 2 ha con gruppi casuali un’accuratezza bilanciata di [[v4|Accuratezza bilanciata [%]]]% e un’AUC di [[v4|AUC]]; con blocchi spaziali scende a [[v5|Accuratezza bilanciata [%]]]%, il livello del caso, e alla soglia 0,5 non segnala alcuna frana. Come nel confronto di Brenning, l’albero adatta le proprie soglie ai dettagli dell’area di stima, e la validazione casuale nasconde questo sovradattamento.',
        ],
        gen=dict(n=260, lato=40, blocchi=3, rilievi=14, prefisso='F', classi=['stabile', 'frana'],
                 variabili=['pendenza_gradi', 'curvatura', 'area_drenata_log10', 'distanza_strada_m'], media=[25, 0, 3.5, 500],
                 sd=[8, 1.5, 0.6, 150], cifre=[1, 2, 2, 0], scala=[6, 4, 6, 10], rumore=[0.3, 0.6, 0.4, 0.2], b=[1.3, -0.7, 0.6, -0.3],
                 b0=-2.6, latente=1.0, scala_latente=8),
        columns=dict(COLS, blocco='blocco spaziale di 13,3 km di lato, da 1 a 9', classe='frana oppure stabile', pendenza_gradi='pendenza del versante, gradi',
                     curvatura='curvatura del profilo, 1/100 m; negativa nelle forme concave', area_drenata_log10='logaritmo in base 10 dell’area drenata, m²',
                     distanza_strada_m='distanza dalla strada più vicina, m'),
        dataset='Campione sintetico di 260 celle di un inventario delle frane superficiali',
        processing=['Variabili standardizzate come somme di 14 rilievi gaussiani con scale da 4 a 10 km più rumore indipendente, poi riportate a medie e deviazioni standard dichiarate.',
                    'Logit della probabilità di frana = −2,6 + 1,3 × pendenza − 0,7 × curvatura + 0,6 × area drenata − 0,3 × distanza dalla strada + 1,0 × campo latente con scala di 8 km.',
                    'Blocchi spaziali: griglia di 3 × 3 quadrati di 13,3 km.'],
        limits=['Nessuna distinzione fra area di distacco e accumulo, nessun errore di cartografia dell’inventario.'],
    ),
    'M16-f': dict(
        planet='Talos f', family='desert', seed=16061,
        title='Rocce alterate da fluidi idrotermali nel deserto di Talos f',
        question='Gli indici spettrali permettono di riconoscere le rocce alterate da fluidi idrotermali in aree nuove del deserto di Talos f, e quanto pesa la scala delle variabili nel metodo dei vicini?',
        narrative=[
            'Nel deserto di Talos f un rilievo di terreno ha classificato 280 affioramenti come alterati o inalterati da fluidi idrotermali. Per ciascuno si dispone di due indici spettrali, rapporti fra bande con valori vicini a 1, e della quota in metri.',
            'Sulla Terra lo strumento ASTER registra tre bande fra 0,52 e 0,86 µm e sei bande fra 1,60 e 2,43 µm, scelte soprattutto per riconoscere minerali; L. C. Rowan e colleghi le hanno usate per cartografare le zone di alterazione idrotermale del distretto di Cuprite, in Nevada.',
            'Nel generatore la probabilità di alterazione dipende dai due indici e da un campo latente, mentre la quota non ha alcun ruolo. Gli indici variano di pochi centesimi, la quota di centinaia di metri: senza standardizzazione le distanze del metodo dei vicini dipendono quasi soltanto dalla quota.',
        ],
        steps=[
            'Confronta i 15 vicini con variabili standardizzate e in unità originali, con validazione casuale.',
            'Ripeti il confronto con validazione spaziale.',
            'Verifica che regressione logistica e albero diano gli stessi risultati nelle due scale.',
        ],
        limitations=['Campione sintetico: gli indici spettrali reali risentono di copertura detritica, vernice del deserto e correzione atmosferica, qui assenti.'],
        sources=[dict(label='Rowan e colleghi 2003 · Mapping hydrothermally altered rocks at Cuprite, Nevada, using ASTER, Economic Geology 98', url='https://www.usgs.gov/publications/mapping-hydrothermally-altered-rocks-cuprite-nevada-using-advanced-spaceborne-thermal')],
        names=dict(campione='Affioramenti classificati sul terreno', pos='alterata', neg='inalterata',
                   variabili='"indice_argille", "indice_ferro", "quota_m"'),
        variants=[dict(modello='knn15'), dict(modello='knn15', scala='originali'), dict(modello='knn15', validazione='spaziale'),
                  dict(modello='knn15', scala='originali', validazione='spaziale'), dict(scala='originali'), dict(modello='albero2'),
                  dict(modello='albero2', scala='originali')],
        observe={'3': 'Gli errori sono distribuiti su tutta l’area, le tre curve ROC quasi coincidono, e le probabilità previste delle due classi si sovrappongono ampiamente fra 0,2 e 0,7.'},
        interpretation=[
            'Con variabili standardizzate i 15 vicini raggiungono un’accuratezza bilanciata di [[v1|Accuratezza bilanciata [%]]]% con gruppi casuali e di [[v3|Accuratezza bilanciata [%]]]% con blocchi spaziali, con AUC [[v1|AUC]] e [[v3|AUC]]. In unità originali scendono a [[v2|Accuratezza bilanciata [%]]]% e [[v4|Accuratezza bilanciata [%]]]%, con AUC [[v2|AUC]] e [[v4|AUC]]: le distanze dipendono quasi soltanto dalla quota, che nel generatore non influisce sull’alterazione, e i vicini diventano affioramenti di quota simile.',
            'In unità originali la validazione casuale resta a [[v2|Accuratezza bilanciata [%]]]%, sopra il caso, mentre quella spaziale si ferma a [[v4|Accuratezza bilanciata [%]]]%: la quota varia in modo regolare nello spazio, per cui affioramenti di quota simile sono spesso vicini sul terreno ed ereditano lo stesso campo latente. In un blocco nuovo questa informazione scompare.',
            'Regressione logistica e albero danno gli stessi risultati nelle due scale, [[v0|Accuratezza bilanciata [%]]]% e [[v5|Accuratezza bilanciata [%]]]% per la logistica, [[v6|Accuratezza bilanciata [%]]]% e [[v7|Accuratezza bilanciata [%]]]% per l’albero: un cambiamento di scala modifica coefficienti e soglie e lascia invariate le previsioni. Con blocchi spaziali la regressione logistica mantiene un’AUC di [[v0|AUC con validazione spaziale]], la più alta fra i modelli disponibili.',
        ],
        gen=dict(n=280, lato=50, blocchi=3, rilievi=14, prefisso='A', classi=['inalterata', 'alterata'],
                 variabili=['indice_argille', 'indice_ferro', 'quota_m'], media=[1.10, 1.25, 900], sd=[0.06, 0.08, 250], cifre=[3, 3, 0],
                 scala=[8, 8, 12], rumore=[0.3, 0.4, 0.1], b=[1.5, 0.8, 0], b0=-0.5, latente=1.2, scala_latente=9),
        columns=dict(COLS, blocco='blocco spaziale di 16,7 km di lato, da 1 a 9', classe='alterata oppure inalterata',
                     indice_argille='rapporto fra bande sensibile ai minerali argillosi, adimensionale',
                     indice_ferro='rapporto fra bande sensibile agli ossidi di ferro, adimensionale', quota_m='quota, m'),
        dataset='Campione sintetico di 280 affioramenti classificati sul terreno',
        processing=['Variabili standardizzate come somme di 14 rilievi gaussiani con scale da 8 a 12 km più rumore indipendente, poi riportate a medie e deviazioni standard dichiarate.',
                    'Logit della probabilità di alterazione = −0,5 + 1,5 × indice delle argille + 0,8 × indice del ferro + 1,2 × campo latente con scala di 9 km; la quota ha coefficiente nullo.',
                    'Blocchi spaziali: griglia di 3 × 3 quadrati di 16,7 km.'],
        limits=['Nessun effetto della copertura detritica o dell’atmosfera sugli indici.'],
    ),
}
