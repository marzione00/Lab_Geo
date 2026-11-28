# M18 · Direzioni: media circolare, lunghezza del risultante, test di Rayleigh, dati assiali e bootstrap.
CODE = r"""# {{campione}}: azimut in gradi da nord in senso orario, {{natura}}. Il controllo della declinazione ruota
# tutte le misure; quello del trattamento sceglie fra direzioni e assi, con gli angoli raddoppiati.
d <- observations
stopifnot(all(c("gruppo", "azimut") %in% names(d)), all(d$azimut >= 0 & d$azimut < 360),
          all(d$gruppo %in% c("{{G1}}", "{{G2}}")))
k <- if (p$trattamento == "assiale") 2 else 1
giro <- 360 / k
a <- (d$azimut + p$declinazione) %% giro
sel <- switch(p$campione, tutti = rep(TRUE, nrow(d)), g1 = d$gruppo == "{{G1}}", g2 = d$gruppo == "{{G2}}")
x <- a[sel]

# Statistiche circolari sugli angoli moltiplicati per k: direzione media, lunghezza media del risultante,
# deviazione standard circolare, concentrazione di von Mises e test di Rayleigh; media aritmetica a confronto.
rad <- pi / 180
media_c <- function(v) (atan2(mean(sin(k * v * rad)), mean(cos(k * v * rad))) / rad / k) %% giro
erre <- function(v) sqrt(mean(sin(k * v * rad))^2 + mean(cos(k * v * rad))^2)
scarto <- function(v, m) (v - m + giro / 2) %% giro - giro / 2
kappa <- function(r) {
  if (r < 0.53) return(2 * r + r^3 + 5 * r^5 / 6)
  if (r < 0.85) return(-0.4 + 1.39 * r + 0.43 / (1 - r))
  1 / (r^3 - 4 * r^2 + 3 * r)
}
n <- length(x)
m <- media_c(x)
R <- erre(x)
p_rayleigh <- min(1, exp(sqrt(1 + 4 * n + 4 * (n^2 - (n * R)^2)) - (1 + 2 * n)))
ang <- function(v) f(round(v, 1) %% giro, 4)

# Intervallo bootstrap della direzione media e differenza fra le direzioni medie dei due gruppi, con 1000
# ricampionamenti; gli scarti sono riportati nell'intervallo da −giro/2 a giro/2 prima dei quantili.
B <- 1000
boot <- replicate(B, scarto(media_c(sample(x, n, TRUE)), m))
x1 <- a[d$gruppo == "{{G1}}"]
x2 <- a[d$gruppo == "{{G2}}"]
diff12 <- scarto(media_c(x2), media_c(x1))
boot12 <- replicate(B, scarto(media_c(sample(x2, length(x2), TRUE)), media_c(sample(x1, length(x1), TRUE))))
ci <- quantile(boot, c(0.025, 0.975), names = FALSE)
ci12 <- quantile(scarto(boot12, diff12), c(0.025, 0.975), names = FALSE) + diff12
metrics <- metric(
  "Misure" = n,
  "Direzione media circolare [°]" = ang(m),
  "Media aritmetica degli angoli [°]" = ang(mean(x)),
  "Lunghezza media del risultante" = f(R, 2),
  "Deviazione standard circolare [°]" = f(round(sqrt(-2 * log(R)) / rad / k, 1), 4),
  "Concentrazione di von Mises" = f(kappa(R), 2),
  "p del test di Rayleigh" = if (p_rayleigh < 0.001) "< 0.001" else f(p_rayleigh, 2),
  "Limite inferiore al 95% [°]" = ang(m + ci[1]),
  "Limite superiore al 95% [°]" = ang(m + ci[2]),
  "Direzione media di {{G1}} [°]" = ang(media_c(x1)),
  "Direzione media di {{G2}} [°]" = ang(media_c(x2)),
  "Differenza {{G2}} meno {{G1}} [°]" = f(round(diff12, 1), 4),
  "Limite inferiore della differenza [°]" = f(round(ci12[1], 1), 4),
  "Limite superiore della differenza [°]" = f(round(ci12[2], 1), 4)
)
data <- data.frame(misura = d$misura, gruppo = d$gruppo, azimut = d$azimut, azimut_ruotato = a,
                   selezionato = sel)

# Diagramma a rosa con direzione circolare e media aritmetica; direzioni dei due gruppi con i vettori medi;
# medie circolare e aritmetica di misure ruotate, riportate al riferimento iniziale.
rosa <- data.frame(ang = if (k == 2) c(x, x + 180) else x)
g1 <- ggplot(rosa, aes(ang)) +
  geom_histogram(breaks = seq(0, 360, 10), fill = col_geo[1], colour = "#F5F6F3", boundary = 0) +
  annotate("segment", x = c(m, m + 180)[seq_len(k)], xend = c(m, m + 180)[seq_len(k)], y = 0,
           yend = R * max(table(cut(rosa$ang, seq(0, 360, 10)))), colour = "#122D3B", linewidth = 1.4) +
  geom_vline(xintercept = mean(x), linetype = "dashed", colour = col_geo[2]) +
  coord_polar(start = 0) + scale_x_continuous(limits = c(0, 360), breaks = seq(0, 315, 45)) +
  labs(title = "Diagramma a rosa",
       subtitle = "Linea scura: direzione media circolare · tratteggio: media aritmetica", x = NULL, y = NULL)
pt <- data.frame(ang = a, r = ifelse(d$gruppo == "{{G1}}", 1, 1.15), gruppo = d$gruppo)
vm <- data.frame(ang = c(media_c(x1), media_c(x2)), r = c(erre(x1), erre(x2)), gruppo = c("{{G1}}", "{{G2}}"))
if (k == 2) {
  pt <- rbind(pt, transform(pt, ang = ang + 180))
  vm <- rbind(vm, transform(vm, ang = ang + 180))
}
g2 <- ggplot(pt, aes(ang, r, colour = gruppo)) + geom_point(alpha = 0.6, size = 1.8) +
  geom_segment(data = vm, aes(x = ang, xend = ang, y = 0, yend = r), linewidth = 1.4) +
  scale_colour_manual(values = col_geo[1:2]) + coord_polar(start = 0) +
  scale_x_continuous(limits = c(0, 360), breaks = seq(0, 315, 45)) + scale_y_continuous(limits = c(0, 1.2)) +
  labs(title = "Direzioni dei gruppi", subtitle = "Segmenti: direzione media e lunghezza media del risultante",
       x = NULL, y = NULL)
rot <- seq(-180, 180, 5)
med <- t(sapply(rot, function(r) {
  v <- (x + r) %% giro
  m + scarto(c(media_c(v), mean(v)) - r, m)
}))
rot_d <- data.frame(rotazione = rep(rot, 2), media = c(med[, 1], med[, 2]),
                    tipo = rep(c("Circolare", "Aritmetica"), each = length(rot)))
g3 <- ggplot(rot_d, aes(rotazione, media, colour = tipo)) + geom_line(linewidth = 1) +
  scale_colour_manual(values = c("Circolare" = "#122D3B", "Aritmetica" = col_geo[2])) +
  labs(title = "Medie dopo una rotazione", subtitle = "Misure ruotate, medie riportate al riferimento iniziale",
       x = "Rotazione applicata [°]", y = "Media [°]")
plots <- list(g1, g2, g3)
"""

MODULE = dict(
    id='M18',
    prerequisites=['M02', 'M18'],
    preparation='Seno, coseno e atan2, vettori nel piano, bootstrap, valore p di un test.',
    formula=r'\begin{gathered}\bar C=\dfrac{1}{n}\sum_i\cos k\theta_i,\quad \bar S=\dfrac{1}{n}\sum_i\sin k\theta_i,\quad \bar\theta=\dfrac{1}{k}\operatorname{atan2}\!\left(\bar S,\bar C\right),\quad \bar R=\sqrt{\bar C^2+\bar S^2}\\ s=\dfrac{\sqrt{-2\ln\bar R}}{k},\qquad p\approx\exp\!\left(\sqrt{1+4n+4\left(n^2-n^2\bar R^2\right)}-(1+2n)\right)\end{gathered}',
    formulaExplanation='Ogni angolo θ diventa un vettore unitario; per i dati assiali gli angoli vengono moltiplicati per k = 2, perché θ e θ + 180° rappresentano lo stesso asse. La direzione media è l’angolo del vettore medio, diviso per k; la sua lunghezza R̄ va da 0, per misure disperse o in direzioni opposte, a 1, per misure coincidenti. s è la deviazione standard circolare. Il test di Rayleigh, con l’approssimazione indicata, confronta l’ipotesi di direzioni uniformi con quella di una direzione preferenziale.',
    controls=[
        dict(key='trattamento', type='select', label='Natura delle misure', value='direzionale',
             options=[dict(value='direzionale', label='Direzioni con verso'), dict(value='assiale', label='Assi senza verso, angoli raddoppiati')]),
        dict(key='campione', type='select', label='Misure analizzate', value='tutti',
             options=[dict(value='tutti', label='Tutte le misure'), dict(value='g1', label='Gruppo {{G1}}'), dict(value='g2', label='Gruppo {{G2}}')]),
        dict(key='declinazione', type='number', label='Rotazione delle misure, per esempio la declinazione magnetica [°]', value=0, min=-30, max=30, step=1),
    ],
    code=CODE,
    limitations=[
        'Il test di Rayleigh confronta l’uniformità con un’unica direzione preferenziale: con due direzioni opposte la lunghezza del risultante resta piccola anche se le misure sono concentrate.',
        'Gli intervalli bootstrap presuppongono misure indipendenti, mentre misure dello stesso affioramento o della stessa struttura sono spesso correlate.',
        'La concentrazione di von Mises è stimata con un’approssimazione a partire dalla lunghezza media del risultante, distorta verso l’alto nei campioni piccoli.',
    ],
    sources=[dict(label='Fisher 1993 · Statistical Analysis of Circular Data, Cambridge University Press', url='https://doi.org/10.1017/CBO9780511564345')],
    reading='Con il trattamento [[p.trattamento]], [[Misure]] misure e una rotazione di [[p.declinazione]]°, la direzione media circolare vale [[Direzione media circolare [°]]]°, con intervallo bootstrap al 95% da [[Limite inferiore al 95% [°]]]° a [[Limite superiore al 95% [°]]]°, mentre la media aritmetica degli angoli vale [[Media aritmetica degli angoli [°]]]°. La lunghezza media del risultante vale [[Lunghezza media del risultante]], la deviazione standard circolare [[Deviazione standard circolare [°]]]° e la concentrazione di von Mises [[Concentrazione di von Mises]]; p del test di Rayleigh: [[p del test di Rayleigh]]. Le direzioni medie dei gruppi sono [[Direzione media di {{G1}} [°]]]° per {{G1}} e [[Direzione media di {{G2}} [°]]]° per {{G2}}, con differenza [[Differenza {{G2}} meno {{G1}} [°]]]° e intervallo al 95% da [[Limite inferiore della differenza [°]]]° a [[Limite superiore della differenza [°]]]°.',
    variants=[],
    seed_help='Il seme determina i 1000 ricampionamenti bootstrap degli intervalli.',
    guide=dict(
        introduction='Un angolo misurato dal nord ricomincia dopo 360°: 359° e 1° sono direzioni vicine, e la loro media aritmetica, 180°, indica la direzione opposta. La soluzione tratta ogni misura come un vettore unitario, ne calcola la direzione media e la concentrazione, verifica l’ipotesi di uniformità, confronta due gruppi con il bootstrap e distingue le direzioni dagli assi.',
        hints=[
            'Qual è la media aritmetica di 350° e 10°, e quale direzione rappresenta?',
            'Due misure a 10° e a 190° descrivono la stessa struttura se si tratta di un asse senza verso?',
            'Quanto vale la lunghezza media del risultante se metà delle misure punta verso est e metà verso ovest?',
        ],
        stages=[
            dict(title='Ruotare e selezionare le misure', blocks=[0],
                 explanation='Il codice verifica colonne e gruppi, fissa k = 2 per i dati assiali, applica la rotazione con il resto della divisione per 360° o per 180°, e seleziona il campione analizzato.',
                 observe='Con i parametri iniziali il campione contiene [[v0|Misure]] misure.'),
            dict(title='Calcolare le statistiche circolari', blocks=[1],
                 explanation='media_c somma seni e coseni degli angoli moltiplicati per k e usa atan2 per ottenere la direzione del vettore medio; erre ne calcola la lunghezza; scarto riporta una differenza fra angoli nell’intervallo centrato sullo zero. kappa approssima la concentrazione di von Mises a partire dalla lunghezza media del risultante, e il valore p del test di Rayleigh usa un’approssimazione classica.',
                 observe='La direzione media circolare vale [[v0|Direzione media circolare [°]]]° e la media aritmetica degli angoli [[v0|Media aritmetica degli angoli [°]]]°.'),
            dict(title='Bootstrap della direzione media e dei gruppi', blocks=[2],
                 explanation='Il bootstrap ricampiona le misure con reinserimento e calcola gli scarti angolari delle direzioni medie da quella osservata, così che i quantili restino validi anche a cavallo del nord. Per la differenza fra i gruppi le due serie di misure vengono ricampionate separatamente.',
                 observe='La differenza fra le direzioni medie dei gruppi vale [[v0|Differenza {{G2}} meno {{G1}} [°]]]°.'),
            dict(title='Rappresentare direzioni e medie', blocks=[3],
                 explanation='Il diagramma a rosa conta le misure in settori di 10°; per i dati assiali ogni misura compare due volte, a θ e a θ + 180°. Il secondo grafico mostra le misure dei due gruppi su due cerchi con i loro vettori medi. Il terzo applica rotazioni da −180° a 180° e riporta le due medie al riferimento iniziale: la media circolare resta costante, quella aritmetica dipende dalla posizione dello zero.',
                 observe='La media circolare resta costante al variare della rotazione, mentre quella aritmetica cambia e salta quando le misure attraversano lo zero.'),
        ],
        interpretation=[],
        alternatives=[
            'Il pacchetto circular stima la distribuzione di von Mises e offre test di uniformità e di confronto fra campioni.',
            'Il test di Watson-Williams confronta le direzioni medie di più campioni, sotto l’ipotesi di distribuzioni di von Mises con la stessa concentrazione.',
            'Per orientazioni nello spazio, come linee e piani, si usano gli autovalori del tensore di orientazione e le proiezioni stereografiche.',
        ],
        pitfalls=[
            'Calcolare la media aritmetica degli angoli: il risultato dipende dalla posizione dello zero.',
            'Trattare come direzioni degli assi registrati fra 0° e 180°: misure a 5° e a 175° descrivono orientazioni vicine.',
            'Unire gruppi con direzioni opposte e concludere dalla lunghezza del risultante che le misure sono disperse.',
        ],
    ),
)

WORLDS = {
    'M18-b': dict(
        planet='Zefiro b', family='gas', seed=18021,
        title='Venti alternati nelle bande di nubi di Zefiro b',
        question='Le nubi di due bande adiacenti di Zefiro b si muovono in direzioni casuali, come suggerisce l’insieme delle misure, oppure seguono correnti opposte?',
        narrative=[
            'Una sonda in orbita attorno a Zefiro b ha seguito 120 dettagli nuvolosi in due bande adiacenti, una cintura scura e una zona chiara, misurando per ciascuno l’azimut dello spostamento fra due immagini.',
            'Su Giove la circolazione atmosferica è dominata da correnti zonali alternate verso est e verso ovest, con bande rimaste stabili da quando telescopi e sonde le misurano. Nel generatore la cintura si muove verso ovest, a 270°, e la zona verso est, a 90°, con una dispersione dovuta ai moti meridiani e ai vortici.',
            'Un primo esame dell’insieme, senza distinguere le bande, indica direzioni quasi uniformi. L’indagine confronta il campione unito con le due bande, il trattamento come direzioni e come assi, e stima la differenza fra le direzioni medie.',
        ],
        steps=[
            'Leggi lunghezza media del risultante e test di Rayleigh per tutte le misure.',
            'Ripeti l’analisi per la sola cintura e per la sola zona.',
            'Tratta l’insieme come dati assiali e interpreta il risultato.',
        ],
        limitations=['Campione sintetico: le velocità reali delle nubi variano con la latitudine entro ciascuna banda, mentre qui conta soltanto la direzione.'],
        sources=[dict(label='NASA JPL · Wind patterns in Jupiter’s equatorial region, PIA01187', url='https://www.jpl.nasa.gov/images/pia01187-wind-patterns-in-jupiters-equatorial-region-time-set-1/')],
        names=dict(campione='Direzioni di spostamento delle nubi', natura='con il verso del moto', G1='cintura', G2='zona'),
        variants=[dict(campione='g1'), dict(campione='g2'), dict(trattamento='assiale')],
        observe={'3': 'Nel diagramma a rosa le misure formano due gruppi opposti, attorno a est e a ovest, e la direzione media circolare è un segmento quasi nullo; nel grafico dei gruppi i vettori della cintura e della zona sono lunghi e opposti.'},
        interpretation=[
            'Con tutte le misure la lunghezza media del risultante vale [[v0|Lunghezza media del risultante]] e il test di Rayleigh dà p = [[v0|p del test di Rayleigh]]: l’insieme sembra privo di una direzione preferenziale, e la direzione media, [[v0|Direzione media circolare [°]]]°, ha un intervallo al 95% esteso da [[v0|Limite inferiore al 95% [°]]]° a [[v0|Limite superiore al 95% [°]]]°. Separando le bande, la cintura si muove verso [[v1|Direzione media circolare [°]]]° e la zona verso [[v2|Direzione media circolare [°]]]°, con lunghezze del risultante di [[v1|Lunghezza media del risultante]] e [[v2|Lunghezza media del risultante]] e valori p inferiori a 0,001.',
            'Le due direzioni medie differiscono di [[v0|Differenza zona meno cintura [°]]]°, con intervallo da [[v0|Limite inferiore della differenza [°]]]° a [[v0|Limite superiore della differenza [°]]]°: le correnti sono quasi opposte, e nel campione unito i vettori delle due bande si annullano a vicenda. Il test di Rayleigh confronta l’uniformità con una sola direzione preferenziale, per cui una distribuzione con due direzioni opposte gli sfugge.',
            'Trattando l’insieme come dati assiali, la lunghezza del risultante sale a [[v3|Lunghezza media del risultante]] e l’asse medio vale [[v3|Direzione media circolare [°]]]°, la linea est-ovest: il trattamento assiale riconosce l’allineamento delle correnti e perde il loro verso, che per i venti è l’informazione principale. La scelta fra direzioni e assi dipende dalla natura della misura, e qui l’analisi corretta separa le bande.',
        ],
        gen=dict(gruppi=['cintura', 'zona'], prefissi=['C', 'Z'], n=[60, 60], media=[270, 90], kappa=[4, 4], assiale=False),
        columns=dict(misura='identificativo del dettaglio nuvoloso', gruppo='banda: cintura oppure zona', azimut='azimut dello spostamento, gradi da nord in senso orario'),
        dataset='Campione sintetico di 120 direzioni di spostamento di nubi in due bande',
        processing=['Direzioni di von Mises con media 270° e concentrazione 4 nella cintura, media 90° e concentrazione 4 nella zona, 60 misure per banda.',
                    'Angoli arrotondati al grado.'],
        limits=['Nessun errore di posizione delle nubi, nessuna variazione con la latitudine.'],
    ),
    'M18-c': dict(
        planet='Zefiro c', family='gaia', seed=18040,
        title='Le paleocorrenti di un’arenaria fluviale di Zefiro c',
        question='Verso quale direzione scorrevano i fiumi che hanno deposto le arenarie di Zefiro c, e la direzione cambia fra l’unità inferiore e quella superiore?',
        narrative=[
            'In una successione di arenarie fluviali di Zefiro c sono state misurate 90 direzioni di immersione di lamine oblique, 45 nell’unità inferiore e 45 in quella superiore. Le lamine immergono nel verso della corrente, e le misure si addensano attorno al nord.',
            'J. S. Rao e S. Sengupta hanno osservato che per le direzioni, misurate da un’origine arbitraria, la media aritmetica non rappresenta la direzione media e la deviazione standard ordinaria non misura la dispersione. N. I. Fisher riporta fra i suoi esempi di dati circolari gli azimut di lamine oblique usati per ricostruire paleocorrenti.',
            'Le misure del file sono riferite al nord magnetico, e la declinazione della regione vale 8° verso est. Nel generatore le direzioni medie magnetiche delle due unità sono 345° e 20°. L’indagine confronta media aritmetica e media circolare prima e dopo la correzione e stima la differenza di direzione fra le due unità.',
        ],
        steps=[
            'Confronta media aritmetica e media circolare di tutte le misure.',
            'Applica la correzione della declinazione di 8° e confronta di nuovo le due medie.',
            'Stima la differenza fra le direzioni medie delle due unità.',
        ],
        limitations=['Campione sintetico: le paleocorrenti reali variano anche entro una stessa unità, fra canali e barre, e le misure dello stesso strato sono correlate.'],
        sources=[dict(label='Rao e Sengupta 1972 · Mathematical techniques for paleocurrent analysis: treatment of directional data, Mathematical Geology 4', url='https://jammalam.faculty.pstat.ucsb.edu/html/Some%20Publications/1972_IntMathGeology_PaleocurrentAnaly.pdf')],
        names=dict(campione='Direzioni di immersione delle lamine oblique', natura='con il verso della corrente', G1='inferiore', G2='superiore'),
        variants=[dict(declinazione=8), dict(campione='g1'), dict(campione='g2')],
        observe={'3': 'Nel diagramma a rosa le misure si raccolgono attorno al nord, mentre la media aritmetica punta quasi a sud; nel grafico delle rotazioni la media aritmetica salta di oltre 300° quando le misure attraversano lo zero, e quella circolare resta costante.'},
        interpretation=[
            'Con tutte le misure la direzione media circolare vale [[v0|Direzione media circolare [°]]]°, con intervallo al 95% da [[v0|Limite inferiore al 95% [°]]]° a [[v0|Limite superiore al 95% [°]]]°, mentre la media aritmetica degli angoli vale [[v0|Media aritmetica degli angoli [°]]]°, quasi a sud: misure a cavallo del nord, come 350° e 10°, hanno media aritmetica 180°. Nell’unità inferiore la media aritmetica, [[v2|Media aritmetica degli angoli [°]]]°, dista circa 100° dalla direzione circolare, [[v2|Direzione media circolare [°]]]°.',
            'Con la correzione della declinazione di 8° la direzione circolare passa a [[v1|Direzione media circolare [°]]]°, cioè ruota esattamente di 8°, mentre la media aritmetica passa da [[v0|Media aritmetica degli angoli [°]]]° a [[v1|Media aritmetica degli angoli [°]]]°: un cambiamento del riferimento sposta la media aritmetica in modo arbitrario, perché alcune misure attraversano lo zero.',
            'Le due unità hanno direzioni medie di [[v0|Direzione media di inferiore [°]]]° e [[v0|Direzione media di superiore [°]]]°, con differenza [[v0|Differenza superiore meno inferiore [°]]]° e intervallo al 95% da [[v0|Limite inferiore della differenza [°]]]° a [[v0|Limite superiore della differenza [°]]]°, compatibile con i 35° del generatore: la corrente dell’unità superiore è ruotata verso est rispetto a quella inferiore. Le concentrazioni delle due unità, [[v2|Concentrazione di von Mises]] e [[v3|Concentrazione di von Mises]], indicano una dispersione delle paleocorrenti paragonabile.',
        ],
        gen=dict(gruppi=['inferiore', 'superiore'], prefissi=['I', 'S'], n=[45, 45], media=[345, 20], kappa=[3, 4], assiale=False),
        columns=dict(misura='identificativo della misura', gruppo='unità: inferiore oppure superiore', azimut='direzione di immersione delle lamine, gradi dal nord magnetico in senso orario'),
        dataset='Campione sintetico di 90 direzioni di paleocorrente da lamine oblique',
        processing=['Direzioni di von Mises con media 345° e concentrazione 3 nell’unità inferiore, media 20° e concentrazione 4 in quella superiore, 45 misure per unità.',
                    'Angoli riferiti al nord magnetico e arrotondati al grado.'],
        limits=['Nessuna correzione per l’inclinazione degli strati, nessuna dipendenza fra misure.'],
    ),
    'M18-d': dict(
        planet='Zefiro d', family='temperate', seed=18041,
        title='L’orientazione dei clasti nel till di Zefiro d',
        question='Quale direzione del flusso glaciale registrano gli assi maggiori dei clasti nel till di Zefiro d, e che cosa cambia trattandoli come assi senza verso?',
        narrative=[
            'In due affioramenti di till di Zefiro d, uno su un drumlin e uno nella piana circostante, sono state misurate le orientazioni degli assi maggiori di 50 clasti allungati per affioramento. Un asse non ha verso: l’orientazione a 20° e quella a 200° descrivono la stessa linea, e il file riporta valori fra 0° e 180°.',
            'Le tessiture dei clasti nei till servono, insieme alle strie glaciali, a ricostruire la direzione del flusso del ghiaccio. Nel generatore gli assi del drumlin si concentrano attorno a 25° e quelli della piana attorno a 70°, con maggiore dispersione.',
            'L’indagine confronta il trattamento come direzioni e come assi, per tutte le misure e per i due affioramenti, e stima la differenza di orientazione fra drumlin e piana.',
        ],
        steps=[
            'Calcola direzione media e lunghezza del risultante trattando le misure come direzioni.',
            'Ripeti con il trattamento assiale e confronta le direzioni medie dei due affioramenti.',
            'Confronta media aritmetica e media circolare degli assi del drumlin.',
        ],
        limitations=['Campione sintetico: le misure reali includono l’inclinazione degli assi, e le tessiture si descrivono di solito con gli autovalori del tensore di orientazione in tre dimensioni.'],
        sources=[dict(label='AntarcticGlaciers.org · Clast shape, till fabrics and striae', url='https://www.antarcticglaciers.org/glacial-geology/techniques/clast-shape-till-fabrics-and-striae/')],
        names=dict(campione='Orientazioni degli assi maggiori dei clasti', natura='assi senza verso registrati fra 0 e 180', G1='drumlin', G2='piana'),
        variants=[dict(trattamento='assiale'), dict(trattamento='assiale', campione='g1'), dict(trattamento='assiale', campione='g2')],
        observe={'3': 'Trattate come direzioni, tutte le misure occupano la metà orientale del diagramma a rosa e la direzione media punta a nord-est; nel grafico dei gruppi le misure dei due affioramenti si sovrappongono fra 0° e 180°.'},
        interpretation=[
            'Trattate come direzioni, le orientazioni hanno direzione media [[v0|Direzione media circolare [°]]]° e lunghezza del risultante [[v0|Lunghezza media del risultante]]; trattate come assi, [[v1|Direzione media circolare [°]]]° e [[v1|Lunghezza media del risultante]]. La concentrazione apparente delle direzioni nasce dal registro fra 0° e 180°: tutti gli angoli stanno nella metà orientale del cerchio, e misure vicine a 0° e a 180°, che descrivono assi quasi paralleli, appaiono opposte.',
            'Sul drumlin l’asse medio vale [[v2|Direzione media circolare [°]]]°, vicino ai 25° del generatore, mentre il trattamento direzionale lo sposta a [[v0|Direzione media di drumlin [°]]]°; la media aritmetica delle orientazioni del drumlin, [[v2|Media aritmetica degli angoli [°]]]°, risente degli assi vicini a 180°, che descrivono la stessa linea di quelli vicini a 0°. Nella piana l’asse medio vale [[v3|Direzione media circolare [°]]]°, con lunghezza del risultante [[v3|Lunghezza media del risultante]], più bassa di quella del drumlin, [[v2|Lunghezza media del risultante]].',
            'Con il trattamento assiale la differenza fra piana e drumlin vale [[v1|Differenza piana meno drumlin [°]]]°, con intervallo al 95% da [[v1|Limite inferiore della differenza [°]]]° a [[v1|Limite superiore della differenza [°]]]°, che comprende i 45° del generatore: i due affioramenti registrano orientazioni del flusso diverse.',
        ],
        gen=dict(gruppi=['drumlin', 'piana'], prefissi=['D', 'P'], n=[50, 50], media=[25, 70], kappa=[2.5, 1.2], assiale=True),
        columns=dict(misura='identificativo del clasto', gruppo='affioramento: drumlin oppure piana', azimut='orientazione dell’asse maggiore, gradi da nord in senso orario, fra 0 e 180'),
        dataset='Campione sintetico di 100 orientazioni di assi maggiori di clasti in due affioramenti di till',
        processing=['Angoli doppi di von Mises con media 50° e concentrazione 2,5 sul drumlin, media 140° e concentrazione 1,2 nella piana, 50 misure per affioramento; gli angoli vengono poi dimezzati.',
                    'Orientazioni fra 0° e 180°, arrotondate al grado.'],
        limits=['Nessuna inclinazione degli assi, nessuna selezione dei clasti per forma.'],
    ),
    'M18-f': dict(
        planet='Zefiro f', family='forest', seed=18061,
        title='La direzione di caduta degli alberi dopo una tempesta su Zefiro f',
        question='In quale direzione sono caduti gli alberi abbattuti da una tempesta nella foresta di Zefiro f, e la direzione cambia fra la cresta e il fondovalle?',
        narrative=[
            'Dopo una tempesta, in una foresta di Zefiro f sono stati rilevati 120 alberi sradicati, 70 su una cresta esposta e 50 in un fondovalle. Per ciascuno si registra l’azimut di caduta, dalla base del tronco verso la chioma.',
            'T. Abe e colleghi hanno usato le distribuzioni circolari delle direzioni dei tronchi caduti come indicatore dei regimi di disturbo delle foreste, e hanno trovato la concentrazione più forte nella foresta più esposta agli schianti da vento.',
            'Nel generatore gli alberi della cresta cadono attorno a 65°, quelli del fondovalle attorno a 100° e con maggiore dispersione, perché la valle devia il vento. L’indagine stima le due direzioni medie, la loro differenza con un intervallo bootstrap e la concentrazione nei due ambienti.',
        ],
        steps=[
            'Leggi direzione media e test di Rayleigh per tutti gli alberi.',
            'Confronta direzione media, lunghezza del risultante e concentrazione di cresta e fondovalle.',
            'Valuta l’intervallo al 95% della differenza fra le due direzioni medie.',
        ],
        limitations=['Campione sintetico: gli alberi abbattuti da una stessa raffica non sono indipendenti, e la caduta dipende anche dalla specie e dalla pendenza.'],
        sources=[dict(label='Abe e colleghi 2012 · Circular distributions of fallen logs as an indicator of forest disturbance regimes', url='https://agris.fao.org/search/en/records/65de52344c5aef494fdbab79')],
        names=dict(campione='Direzioni di caduta degli alberi', natura='con il verso della caduta, dalla base alla chioma', G1='cresta', G2='valle'),
        variants=[dict(campione='g1'), dict(campione='g2')],
        observe={'3': 'Nel diagramma a rosa le cadute si raccolgono fra nord-est ed est, e la media aritmetica quasi coincide con la direzione circolare; nel grafico dei gruppi il vettore della cresta è più lungo di quello del fondovalle e ruotato verso nord.'},
        interpretation=[
            'Gli alberi sono caduti verso [[v0|Direzione media circolare [°]]]°, con intervallo al 95% da [[v0|Limite inferiore al 95% [°]]]° a [[v0|Limite superiore al 95% [°]]]° e valore p del test di Rayleigh inferiore a 0,001: la tempesta ha imposto una direzione preferenziale netta. La media aritmetica, [[v0|Media aritmetica degli angoli [°]]]°, resta vicina perché le misure stanno lontano dallo zero.',
            'Sulla cresta la direzione media vale [[v1|Direzione media circolare [°]]]° con lunghezza del risultante [[v1|Lunghezza media del risultante]] e concentrazione [[v1|Concentrazione di von Mises]]; nel fondovalle [[v2|Direzione media circolare [°]]]°, [[v2|Lunghezza media del risultante]] e [[v2|Concentrazione di von Mises]]. Come nelle foreste studiate da Abe e colleghi, il sito più esposto ha le cadute più concentrate, mentre nel fondovalle il vento deviato produce direzioni più disperse.',
            'La differenza fra fondovalle e cresta vale [[v0|Differenza valle meno cresta [°]]]°, con intervallo bootstrap da [[v0|Limite inferiore della differenza [°]]]° a [[v0|Limite superiore della differenza [°]]]°, che esclude lo zero e comprende i 35° del generatore. Il campione unito, con direzione media [[v0|Direzione media circolare [°]]]°, descrive una situazione intermedia che non corrisponde a nessuno dei due ambienti.',
        ],
        gen=dict(gruppi=['cresta', 'valle'], prefissi=['R', 'V'], n=[70, 50], media=[65, 100], kappa=[6, 2.5], assiale=False),
        columns=dict(misura='identificativo dell’albero', gruppo='ambiente: cresta oppure valle', azimut='direzione di caduta, gradi da nord in senso orario'),
        dataset='Campione sintetico di 120 direzioni di caduta di alberi sradicati',
        processing=['Direzioni di von Mises con media 65° e concentrazione 6 sulla cresta (70 alberi), media 100° e concentrazione 2,5 nel fondovalle (50 alberi).',
                    'Angoli arrotondati al grado.'],
        limits=['Nessuna dipendenza fra alberi vicini, nessun effetto della specie.'],
    ),
}
