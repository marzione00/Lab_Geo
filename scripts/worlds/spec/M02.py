# M02 · Programmare in R: funzioni di pulizia e di sintesi di un registro di campagna.
CODE = r"""# Registro grezzo: una riga per stazione e data, con l'unità dichiarata da ciascuna registrazione.
grezzo <- observations
grezzo$data <- as.Date(grezzo$data)
codice_mancante <- {{sentinella}}
stopifnot(all(c("stazione", "data", "valore", "unita") %in% names(grezzo)))
ripetute <- sum(duplicated(grezzo[, c("stazione", "data")]))
mancanti <- sum(grezzo$valore == codice_mancante)
altre_unita <- sum(grezzo$unita != "{{unit}}")

# Funzioni di pulizia e di sintesi: ciascuna scelta del controllo attiva o disattiva un passaggio.
conversioni <- {{conversioni}}
pulisci <- function(d, sentinella, unita, duplicati) {
  if (sentinella == "escluso") d$valore[d$valore == codice_mancante] <- NA
  if (unita == "convertite") d$valore <- mapply(function(v, u) conversioni[[u]](v), d$valore, d$unita)
  if (duplicati == "rimosse") d <- d[!duplicated(d[, c("stazione", "data")]), ]
  d
}
riassumi <- function(d) {
  s <- split(d$valore, d$stazione)
  data.frame(stazione = names(s), misure = sapply(s, function(v) sum(!is.na(v))),
             media = sapply(s, mean, na.rm = TRUE), mediana = sapply(s, median, na.rm = TRUE),
             massimo = sapply(s, max, na.rm = TRUE), row.names = NULL)
}

# Registro con le scelte correnti e registro con tutti i passaggi di pulizia, per confrontare le medie.
pulito <- pulisci(grezzo, p$sentinella, p$unita, p$duplicate)
sintesi <- riassumi(pulito)
completo <- riassumi(pulisci(grezzo, "escluso", "convertite", "rimosse"))
scarto <- max(abs(sintesi$media - completo$media))
alta <- which.max(sintesi$media)
metrics <- metric(
  "Righe nel registro" = nrow(grezzo),
  "Righe ripetute" = ripetute,
  "Codici di dato mancante" = mancanti,
  "Registrazioni in altre unità" = altre_unita,
  "Righe analizzate" = nrow(pulito),
  "Media complessiva [{{unit}}]" = f(mean(pulito$valore, na.rm = TRUE), 4),
  "Stazione con la media più alta" = sintesi$stazione[alta],
  "Media più alta [{{unit}}]" = f(sintesi$media[alta], 4),
  "Scarto massimo dalle medie con pulizia completa [{{unit}}]" = f(scarto, 3)
)
data <- sintesi
data[, 3:5] <- round(data[, 3:5], 3)

# Serie delle stazioni dopo le scelte correnti e confronto delle medie con la pulizia completa.
g1 <- ggplot(pulito[!is.na(pulito$valore), ], aes(x = data, y = valore)) +
  geom_line(colour = col_geo[1], linewidth = 0.5) + facet_wrap(~stazione, scales = "free_y") +
  scale_x_date(breaks = scales::breaks_pretty(3), labels = scales::label_date_short()) +
  theme(axis.text = element_text(size = 10)) +
  labs(title = "{{titolo1}}", subtitle = paste("Codice mancante:", p$sentinella, "· unità:", p$unita, "· righe ripetute:", p$duplicate),
       x = NULL, y = "{{ylab}}")
confronto <- rbind(data.frame(stazione = sintesi$stazione, media = sintesi$media, versione = "Scelte correnti"),
                   data.frame(stazione = completo$stazione, media = completo$media, versione = "Pulizia completa"))
g2 <- ggplot(confronto, aes(x = stazione, y = media, fill = versione)) +
  geom_col(position = position_dodge(width = 0.75), width = 0.7) +
  scale_fill_manual(values = c("Scelte correnti" = col_geo[2], "Pulizia completa" = col_geo[1])) +
  labs(title = "Media per stazione", subtitle = "Scelte correnti e registro con tutti i passaggi di pulizia",
       x = NULL, y = "Media [{{unit}}]")
plots <- list(g1, g2)
"""

MODULE = dict(
    id='M02',
    prerequisites=['M01', 'M02'],
    preparation='Data frame, funzioni con argomenti, liste, split e applicazione di una funzione a più gruppi.',
    formula=r'\bar x_s=\frac{1}{n_s}\sum_{i\in s,\ x_i\ \mathrm{valido}} c_{u_i}(x_i)',
    formulaExplanation='La media della stazione s usa le sole misure valide, ciascuna riportata nell’unità comune dalla funzione c associata all’unità dichiarata u_i; n_s conta le misure valide dopo la rimozione delle righe ripetute.',
    controls=[
        dict(key='sentinella', type='select', label='Codice {{sentinella}} di dato mancante', value='escluso',
             options=[dict(value='escluso', label='Trattato come dato mancante'), dict(value='incluso', label='Lasciato come valore numerico')]),
        dict(key='unita', type='select', label='Unità di misura', value='convertite',
             options=[dict(value='convertite', label='Convertite in {{unit}}'), dict(value='ignorate', label='Lasciate come registrate')]),
        dict(key='duplicate', type='select', label='Righe trasmesse due volte', value='rimosse',
             options=[dict(value='rimosse', label='Rimosse'), dict(value='conservate', label='Conservate')]),
    ],
    code=CODE,
    limitations=['Le medie di stazione presuppongono misure confrontabili nel tempo: un cambio di strumento richiede anche un controllo della sua taratura.'],
    sources=[
        dict(label='Wickham 2014 · Tidy data, Journal of Statistical Software 59', url='https://doi.org/10.18637/jss.v059.i10'),
        dict(label='R · documentazione di duplicated', url='https://stat.ethz.ch/R-manual/R-devel/library/base/html/duplicated.html'),
    ],
    reading='Con il codice di dato mancante [[p.sentinella]], le unità [[p.unita]] e le righe ripetute [[p.duplicate]], l’analisi usa [[Righe analizzate]] delle [[Righe nel registro]] righe del registro. La media complessiva vale [[Media complessiva [{{unit}}]]] {{unit}} e la media più alta, [[Media più alta [{{unit}}]]] {{unit}}, appartiene a [[Stazione con la media più alta]]. Rispetto alla pulizia completa le medie di stazione si spostano al massimo di [[Scarto massimo dalle medie con pulizia completa [{{unit}}]]] {{unit}}.',
    variants=[dict(unita='ignorate'), dict(sentinella='incluso'), dict(duplicate='conservate')],
    guide=dict(
        introduction='Prima di qualsiasi analisi un registro di campagna va letto, controllato e reso coerente. La soluzione conta le anomalie del registro grezzo, scrive due funzioni riutilizzabili, una per la pulizia e una per la sintesi per stazione, e misura quanto ciascun passaggio di pulizia sposta le medie.',
        hints=[
            'Che cosa succede alla media di una stazione se un codice −999 viene sommato come un numero qualsiasi?',
            'Quale funzione di R individua le righe che ripetono una combinazione già vista di stazione e data?',
            'Perché scrivere la pulizia come una funzione con argomenti rende più semplice e più sicuro il confronto fra scelte diverse?',
        ],
        stages=[
            dict(title='Esaminare il registro grezzo', blocks=[0],
                 explanation='Il codice converte la colonna data in date, dichiara il codice dei dati mancanti e conta tre anomalie: le combinazioni ripetute di stazione e data, i valori uguali al codice e le registrazioni in unità diverse da {{unit}}.',
                 observe='Il registro contiene [[v0|Righe nel registro]] righe: [[v0|Righe ripetute]] ripetute, [[v0|Codici di dato mancante]] codici di dato mancante e [[v0|Registrazioni in altre unità]] registrazioni in un’altra unità.'),
            dict(title='Scrivere le funzioni', blocks=[1],
                 explanation='conversioni è una lista di funzioni, una per unità, che riportano ogni valore in {{unit}}. pulisci applica i tre passaggi secondo gli argomenti: sostituisce il codice con NA, converte i valori con mapply, che chiama riga per riga la funzione dell’unità dichiarata, ed elimina le righe che duplicated segnala come ripetute. riassumi divide i valori per stazione con split e calcola numero di misure valide, media, mediana e massimo.',
                 observe='Le funzioni non producono risultati finché non vengono chiamate: la stessa coppia serve sia per le scelte correnti sia per la pulizia completa di confronto.'),
            dict(title='Confrontare le scelte', blocks=[2],
                 explanation='Il codice applica pulisci con le scelte dei controlli e, separatamente, con tutti i passaggi attivi; lo scarto massimo fra le medie di stazione misura l’effetto delle scelte correnti.',
                 observe='Con la pulizia completa la media complessiva vale [[v0|Media complessiva [{{unit}}]]] {{unit}} e la stazione con la media più alta è [[v0|Stazione con la media più alta]], con [[v0|Media più alta [{{unit}}]]] {{unit}}.'),
            dict(title='Rappresentare serie e medie', blocks=[3],
                 explanation='Il primo grafico riporta in pannelli separati, ciascuno con la propria scala verticale, le serie delle stazioni dopo le scelte correnti; il secondo confronta le medie di stazione con quelle della pulizia completa.',
                 observe=''),
        ],
        interpretation=[],
        alternatives=[
            'Con il pacchetto dplyr la stessa pulizia si scrive come catena di filter, mutate, distinct e summarise: il risultato coincide e la sequenza dei passaggi resta esplicita.',
            'I codici di dato mancante possono essere dichiarati già in lettura, con l’argomento na.strings di read.csv.',
        ],
        pitfalls=[
            'Un codice numerico di dato mancante lasciato nel calcolo può produrre medie plausibili in apparenza: va cercato prima di ogni sintesi.',
            'duplicated conserva la prima occorrenza di ogni combinazione: se due righe ripetute contengono valori diversi, la scelta di quale conservare va documentata.',
            'Una conversione che sposta lo zero della scala, come quella da kelvin a gradi Celsius, richiede una sottrazione oltre all’eventuale fattore moltiplicativo.',
        ],
    ),
)

COMMON = dict(sentinella=-999, mancanti=0.03, doppie=0.05)

WORLDS = {
    'M02-b': dict(
        planet='Keplero b', family='volcanic', seed=2021,
        title='Il registro delle temperature delle fumarole di Keplero b',
        question='Quale fumarola di Keplero b è la più calda, e quanto cambia la risposta se il registro non viene ripulito?',
        narrative=[
            'Le fumarole emettono gas e vapore ad alta temperatura dai condotti di un vulcano. Le reti di sorveglianza ne registrano la temperatura in continuo con termocoppie infisse nei condotti, perché una variazione del regime termico può accompagnare un cambiamento del sistema idrotermale; sull’isola di Vulcano una rete di quattro fumarole del cono della Fossa registra temperature orarie da oltre trent’anni.',
            'Il registro di Keplero b riporta le medie giornaliere di quattro fumarole, da F1 a F4, per 150 giorni. Il datalogger di F3, sostituito al quarantesimo giorno, ha registrato in kelvin fino al novantacinquesimo; i guasti dei sensori sono codificati con −999 e la trasmissione ha duplicato alcune righe.',
            'L’indagine misura l’effetto di ciascun errore del registro sulle temperature medie e sulla graduatoria delle fumarole.',
        ],
        steps=[
            'Leggi il numero di righe ripetute, di codici mancanti e di registrazioni in kelvin.',
            'Disattiva la conversione delle unità e osserva come cambia la fumarola con la media più alta.',
            'Includi il codice −999 nel calcolo e misura lo spostamento delle medie.',
        ],
        limitations=['Registro sintetico con stagionalità e rumore autocorrelato; nelle fumarole reali la temperatura risponde anche alla pressione atmosferica.'],
        sources=[
            dict(label='GeoNet · Temperatura delle fumarole come serie temporale', url='https://www.geonet.org.nz/news/1j5uTeqdy3hCi69QnUh0su'),
            dict(label='EarthChem · Temperature delle fumarole del cono della Fossa, Vulcano', url='https://ecl.earthchem.org/view.php?id=3652'),
            dict(label='Connor e colleghi · Fumarole del Volcán de Colima e pressione atmosferica', url='https://pure.lib.usf.edu/en/publications/continuous-monitoring-of-hightemperature-fumaroles-on-an-active-l-2/'),
        ],
        names=dict(unit='°C', sentinella='-999', conversioni='list("°C" = function(v) v, "K" = function(v) v - 273.15)',
                   titolo1='Temperature giornaliere delle fumarole', ylab='Temperatura [°C]'),
        observe={'3': 'Con la pulizia completa le quattro serie stanno su livelli ben distinti; con le unità ignorate la serie di F3 salta di 273 gradi fra il quarantesimo e il novantacinquesimo giorno.'},
        interpretation=[
            'Con la pulizia completa la fumarola più calda è [[v0|Stazione con la media più alta]], con una media di [[v0|Media più alta [°C]]] °C. Se le registrazioni in kelvin restano come sono, la media di F3 cresce di circa 100 °C, perché per 56 giorni su 150 i suoi valori sono più alti di 273,15: F3 diventa la fumarola più calda, con [[v1|Media più alta [°C]]] °C, e l’errore di unità cambia la graduatoria. Il codice −999 lasciato nel calcolo sposta le medie fino a [[v2|Scarto massimo dalle medie con pulizia completa [°C]]] °C, le righe ripetute soltanto di [[v3|Scarto massimo dalle medie con pulizia completa [°C]]] °C.',
        ],
        gen=dict(tipo='serie', stazioni=['F1', 'F2', 'F3', 'F4'], inizio='2025-01-01', passo=1, n=150, livello=[96, 182, 318, 405],
                 ampiezza=[1, 4, 6, 8], fase=0.1, rumore=[0.8, 3, 6, 8], rho=0.8, minimo=90, stazione_altra=3, da=40, a=95,
                 inversa='function(v) v + 273.15', unita='°C', unita_altra='K', cifre=1, **COMMON),
        columns=dict(stazione='fumarola', data='giorno della misura', valore='temperatura media giornaliera registrata', unita='unità dichiarata dal datalogger'),
        dataset='Registro sintetico di 150 giorni di temperature di quattro fumarole, con errori di trascrizione',
        processing=['Livelli medi 96, 182, 318 e 405 °C, ciclo annuale e rumore autoregressivo con coefficiente 0,8.', 'Fumarola F3 registrata in kelvin dal giorno 40 al giorno 95.', 'Il 3% dei valori sostituito dal codice −999; il 5% delle righe trasmesso due volte.'],
        limits=['Nessuna variazione del regime termico legata all’attività del vulcano.'],
    ),
    'M02-e': dict(
        planet='Keplero e', family='gaia', seed=2025,
        title='Le piogge giornaliere dei pluviometri di Keplero e',
        question='Quale pluviometro registra la pioggia media giornaliera più alta, e come cambia la risposta se codici mancanti e unità diverse restano nel registro?',
        narrative=[
            'I pluviometri misurano l’altezza della pioggia caduta in millimetri, cioè in litri per metro quadrato. La Guida agli strumenti dell’Organizzazione meteorologica mondiale descrive gli strumenti e le procedure che rendono confrontabili le misure di stazioni diverse.',
            'Il registro di Keplero e riporta un anno di piogge giornaliere di cinque pluviometri, da P1 a P5. Fra il centoventesimo e il duecentoquarantesimo giorno il pluviometro P4 ha trasmesso i valori in centimetri; i giorni senza dato sono codificati con −999 e alcune righe compaiono due volte.',
            'L’indagine scrive una funzione di pulizia e una di sintesi e confronta le medie ottenute con e senza ciascun passaggio.',
        ],
        steps=[
            'Leggi i conteggi delle anomalie del registro.',
            'Confronta la media di P4 con le unità convertite e con le unità ignorate.',
            'Includi il codice −999 e osserva il segno delle medie.',
        ],
        limitations=['Registro sintetico: le piogge giornaliere sono estratte da una distribuzione gamma, senza stagioni e senza correlazione fra stazioni vicine.'],
        sources=[
            dict(label='WMO · Guide to Instruments and Methods of Observation (WMO-No. 8)', url='https://community.wmo.int/node/37733'),
            dict(label='WMO · Misura delle precipitazioni, capitolo 6 della guida', url='https://old.wmo.int/extranet/pages/prog/www/IMOP/publications/CIMO-Guide/Prelim_2018_ed/8_I_6_en_MR_clean.pdf'),
        ],
        names=dict(unit='mm', sentinella='-999', conversioni='list(mm = function(v) v, cm = function(v) v * 10)',
                   titolo1='Pioggia giornaliera dei pluviometri', ylab='Pioggia [mm]'),
        observe={'3': 'Le serie di pioggia sono fatte di molti giorni asciutti e di pochi giorni piovosi; con le unità ignorate i valori di P4 fra il giorno 120 e il giorno 240 diventano dieci volte più piccoli.'},
        interpretation=[
            'Con la pulizia completa P4 è il pluviometro più piovoso, con una media di [[v0|Media più alta [mm]]] mm al giorno. Lasciando i centimetri come registrati, la sua media scende a [[v1|Media più alta [mm]]] mm, perché per 121 giorni i valori sono dieci volte più piccoli. Lasciando il codice −999 nel calcolo tutte le medie diventano negative: un risultato impossibile, che rivela subito l’errore e mostra perché i codici vanno cercati prima di ogni sintesi.',
        ],
        gen=dict(tipo='pioggia', stazioni=['P1', 'P2', 'P3', 'P4', 'P5'], inizio='2025-01-01', passo=1, n=365, livello=[7, 9, 6, 11, 8],
                 prob=[0.3, 0.35, 0.25, 0.4, 0.3], ampiezza=[0, 0, 0, 0, 0], fase=0, rumore=[1, 1, 1, 1, 1], rho=0, minimo=0,
                 stazione_altra=4, da=120, a=240, inversa='function(v) v / 10', unita='mm', unita_altra='cm', cifre=1, **COMMON),
        columns=dict(stazione='pluviometro', data='giorno della misura', valore='pioggia giornaliera registrata', unita='unità dichiarata dalla stazione'),
        dataset='Registro sintetico di un anno di piogge giornaliere di cinque pluviometri, con errori di trascrizione',
        processing=['Giorno piovoso con probabilità fra 0,25 e 0,40; quantità da una distribuzione gamma con forma 0,8 e media fra 6 e 11 mm.', 'Pluviometro P4 registrato in centimetri dal giorno 120 al giorno 240.', 'Il 3% dei valori sostituito dal codice −999; il 5% delle righe trasmesso due volte.'],
        limits=['Nessuna stagionalità e nessuna correlazione spaziale fra le piogge.'],
    ),
    'M02-f': dict(
        planet='Keplero f', family='temperate', seed=2026,
        title='La portata delle sorgenti di Keplero f',
        question='Quale sorgente ha la portata media più alta, e quale errore del registro altera di più il confronto?',
        narrative=[
            'La portata di una sorgente, il volume d’acqua che esce in un secondo, varia con le stagioni e con le piogge che ricaricano l’acquifero. Le sorgenti si classificano per portata media in ordini di grandezza, con una classificazione introdotta nel 1927.',
            'Il registro di Keplero f riporta misure settimanali di quattro sorgenti, da S1 a S4, per tre anni. Per 51 settimane la sorgente S2 è stata misurata con un contatore che registra in metri cubi all’ora; i dati mancanti sono codificati con −999 e alcune misure sono state trascritte due volte.',
            'L’indagine scrive una funzione di pulizia e una di sintesi e confronta le medie ottenute con e senza ciascun passaggio.',
        ],
        steps=[
            'Leggi i conteggi delle anomalie del registro.',
            'Confronta la media di S2 con le unità convertite e con le unità ignorate.',
            'Osserva nel grafico delle serie la stagionalità delle quattro sorgenti.',
        ],
        limitations=['Registro sintetico: portate con un ciclo stagionale sinusoidale e rumore autocorrelato; le sorgenti reali rispondono alle singole piogge con piene e recessioni.'],
        sources=[
            dict(label='USGS · Le sorgenti della Florida e la loro classificazione per portata', url='https://pubs.usgs.gov/fs/1995/0151/report.pdf'),
            dict(label='USGS SIR 2023-5142 · Portata e qualità delle sorgenti di Fort Irwin', url='https://www.usgs.gov/publications/evaluation-characteristics-discharge-and-water-quality-selected-springs-fort-irwin'),
        ],
        names=dict(unit='L/s', sentinella='-999', conversioni='list("L/s" = function(v) v, "m3/h" = function(v) v / 3.6)',
                   titolo1='Portata settimanale delle sorgenti', ylab='Portata [L/s]'),
        observe={'3': 'Le quattro sorgenti seguono lo stesso ciclo stagionale con ampiezze diverse; con le unità ignorate la serie di S2 sale di un fattore 3,6 per 51 settimane.'},
        interpretation=[
            'Con la pulizia completa la sorgente più abbondante è [[v0|Stazione con la media più alta]], con [[v0|Media più alta [L/s]]] L/s. Un metro cubo all’ora vale 1000 litri in 3600 secondi, circa 0,28 L/s: lasciando i valori di S2 in m³/h la sua media cresce, e lo scarto dalle medie con pulizia completa arriva a [[v1|Scarto massimo dalle medie con pulizia completa [L/s]]] L/s. Il codice −999 incluso nel calcolo produce medie negative, [[v2|Media complessiva [L/s]]] L/s per l’insieme delle sorgenti.',
        ],
        gen=dict(tipo='serie', stazioni=['S1', 'S2', 'S3', 'S4'], inizio='2023-01-02', passo=7, n=156, livello=[4.5, 12, 28, 7.5],
                 ampiezza=[1.5, 4, 9, 2.5], fase=0.2, rumore=[0.3, 0.9, 2, 0.5], rho=0.7, minimo=0.2, stazione_altra=2, da=60, a=110,
                 inversa='function(v) v * 3.6', unita='L/s', unita_altra='m3/h', cifre=2, **COMMON),
        columns=dict(stazione='sorgente', data='giorno della misura', valore='portata registrata', unita='unità dichiarata dallo strumento'),
        dataset='Registro sintetico di tre anni di portate settimanali di quattro sorgenti, con errori di trascrizione',
        processing=['Livelli medi 4,5, 12, 28 e 7,5 L/s, ciclo annuale e rumore autoregressivo con coefficiente 0,7.', 'Sorgente S2 registrata in m³/h dalla settimana 60 alla settimana 110.', 'Il 3% dei valori sostituito dal codice −999; il 5% delle righe trascritto due volte.'],
        limits=['Nessuna risposta alle singole piogge e nessuna tendenza pluriennale.'],
    ),
}
