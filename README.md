# GeoStat Lab

**Laboratori interattivi di statistica e coding R per le scienze della Terra**
**Autore: Marzio De Corato** · Modulo didattico di [Topological Manifolds](https://marzione00.github.io/Personal_web_page/) ([repository del sito principale](https://github.com/marzione00/Personal_web_page)).

Versione applicativa **4.2.0** · 33 lezioni a tappe · lingua italiana · materiali [CC BY-NC-SA 4.0](LICENSE.md), codice [PolyForm Noncommercial 1.0.0](LICENSE-CODE.md)

GeoStat Lab accompagna lo studio dei metodi statistici attraverso 159 esperimenti nei quali, modificando parametri e ipotesi, si osservano le conseguenze sui dati simulati, sulle figure e sulle conclusioni. Ogni attività collega il problema scientifico al formalismo matematico e al programma R che ne produce i risultati. L’atlante di 22 pianeti rotanti organizza il percorso; le 11 spedizioni applicative riuniscono i metodi necessari ad affrontare un’indagine più articolata.

Il progetto è un sito statico: l’interprete R opera nel browser mediante webR, mentre ggplot2 genera le rappresentazioni. La distribuzione comprende il motore di calcolo, i pacchetti R e MathJax, affinché l’esecuzione ordinaria non dipenda da CDN esterne. Le presentazioni conservano il template e i caratteri del corso.

[Avvio rapido](#avvio-rapido) · [Pubblicazione su GitHub](#pubblicazione-su-github) · [Moduli](#moduli-e-spedizioni) · [Sicurezza](#sicurezza-e-modello-di-fiducia) · [Documentazione](#documentazione)

## Lezioni a tappe: pianeta principale e pianeta degli esercizi

Le trentatré presentazioni del corso sono lezioni a tappe: ventidue moduli (T00 e M01-M21) e undici spedizioni (P01-P11). Ogni sistema planetario ha un pianeta principale che ospita la lezione, mentre la presentazione di una spedizione si apre dalla pagina della missione: ogni slide è una tappa del sito (`#lezione-<modulo>/N`), e il piè di pagina del PDF distribuito riporta il codice «Sul sito: <pianeta> · N» con il collegamento alla tappa. La tappa ricompone la slide in un pannello del sito, con i riquadri nelle colonne originali, le formule composte da MathJax, le figure ricavate dal sorgente TikZ o dai grafici vettoriali della presentazione e il «Da ricordare»; la copertina è ricomposta come testo e le figure usano lo sfondo, la palette e i grigi del pannello; seguono, in pannelli dello stesso tipo, il codice modificabile ed eseguibile in R nel browser con l’uscita attesa e i laboratori aperti con i parametri del codice o dello scenario della slide. La pagina corrispondente del PDF resta a un clic. Le sezioni della lezione sono le regioni del pianeta, e nell’indice di ogni presentazione i titoli dei capitoli portano alle tappe.

Le tappe sono 1965, con 1472 figure e 926 file di codice. Le uscite attese di 873 frammenti R sono registrate eseguendo il codice in webR, nello stesso ambiente del sito (`scripts/lessons/verify_webr.py`); 25 frammenti richiedono pacchetti che il browser non carica (terra, sf, tseries) e riportano l’uscita di R sul computer; i sei esempi Python di Basalto (T00) si eseguono con Python 3 dall’archivio della lezione; i 22 frammenti delle spedizioni riportano per ora l’uscita di R 4.3.3 sul computer. In tutte le venti lezioni, da Basalto (T00) a Isocrona (M19), le tappe dalla seconda all'ultima hanno anche la spiegazione estesa, in prosa continua nello stesso riquadro del testo della slide.

Ogni lezione ha anche un approfondimento (`#approfondimento-<modulo>`), aperto dalla pagina della lezione, dall’indice delle tappe e dalla pagina testuale del modulo: descrive il fenomeno da cui nascono i dati, la loro origine e la storia dei metodi, con collegamenti alle tappe, calcoli di controllo in R e un elenco di fonti. I testi sono in `content/approfondimenti/<modulo>.md`: paragrafi introduttivi, sezioni `##`, elenchi, formule e collegamenti, con la sezione «Fonti» in chiusura. La compilazione verifica la struttura e i collegamenti alle tappe; `tests/dom.mjs` visualizza ogni approfondimento e compone le sue formule.

Il pianeta compagno di ogni sistema (`#esercizi-<modulo>`, il pianeta c) ospita il lavoro autonomo. Pelago, Tellus, Iride e Aurea hanno i quaderni di esercizi, con scenari A e B nel laboratorio, script dell’esercizio eseguibile e una tabella del confronto da compilare, senza controlli delle risposte, valori attesi o soluzioni del docente. I 240 notebook svolti di M01-M12, in R Markdown con codice, uscite e grafici, si aprono dalle pagine dei pianeti compagni e, nelle lezioni M10-M12, dalle tappe che li citano; per ogni lezione un archivio raccoglie i sorgenti `.Rmd`, le funzioni comuni e i dati. Sorgenti in `lezioni/Notebook_M01-M12`; `python3 -I scripts/lessons/import_notebooks.py` aggiorna l’elenco e gli archivi.

Sorgenti in `lezioni/<modulo>_<pianeta>`, configurazione in `lezioni/lezioni.json`. `python3 -I scripts/lessons/import_lesson.py <modulo>` rigenera tappe, figure, PDF marcato e archivio del progetto R (richiede R, XeLaTeX, Poppler, qpdf, pypdf e Pillow); dopo `npm run build`, `python3 -I scripts/lessons/verify_webr.py` registra le uscite in webR (Playwright con Chromium) e una nuova importazione con `--no-r` le adotta. Le presentazioni M01-M12 hanno un file di codice per slide, T00, M13-M16 e le spedizioni script autonomi. Le copertine delle spedizioni sono scene costruite da `lezioni/Edizione_P01-P11/copertine.py`, rese con Blender Cycles. Le spiegazioni estese sono in `content/lezioni/<modulo>.md`, i valori che citano in `content/lezioni/<modulo>-valori.R`, che si esegue con `Rscript` dalla radice del repository.

Le figure delle tappe sono SVG portati sul pannello scuro da `scripts/lessons/figure_tone.py`, applicato dall’importatore a ogni figura. I colori della palette comune alle presentazioni passano ai token del sito con lo stesso ruolo; testo e tratti restano chiari con la loro tinta, le campiture si invertono in modo monotono in OKLab (una scala di colori resta ordinata, rovesciata come la sua legenda), le intestazioni di tabella e le etichette su fondo scuro restano superfici scure con testo chiaro. Le 27 figure con scale continue o superfici ombreggiate (M11, M12) cambiano soltanto sfondo, grigi e palette; i raster incorporati restano intatti. La stessa trasformazione, in `src/lessons.js`, si applica ai grafici prodotti dal codice eseguito nelle tappe, mentre il file scaricato conserva l’SVG scritto da R; `tests/figure-tone.test.mjs` confronta le due implementazioni su casi comuni (`python3 scripts/lessons/figure_tone.py --fixture tests/figure-tone.fixture.json`). La slide 3 di M01-M06, prima assente dai sorgenti LaTeX, è ricostruita nei file `.tex` con i riquadri, il codice della slide e il diagramma TikZ; il campo `fromPdf` di `lezioni/lezioni.json` resta disponibile per i riquadri presenti soltanto nel PDF.

## Narrazione e taccuino scientifico

La cornice dell’atlante segue una spedizione che ricostruisce conoscenza a partire da osservazioni parziali. La pagina iniziale e i 22 sistemi presentano domande scientifiche specifiche. Su Pelago (M05), nove attività costituiscono una sequenza completa: scelta del bersaglio e selezione, incertezza, ricampionamento. Le altre 150 attività mantengono la prosa didattica precedente.

Ogni laboratorio di Pelago apre con una situazione simulata, una domanda e una previsione; il primo calcolo richiede un’azione esplicita. Dopo l’esecuzione, il commento utilizza le metriche restituite da R. Il taccuino, accessibile dalla navigazione, conserva manualmente la configurazione corrente e gli eventuali due scenari di confronto per ciascuna attività, insieme agli appunti. Il salvataggio aggiorna la registrazione della stessa attività; l’esportazione JSON permette di custodire una copia. La sola visita non viene conteggiata come apprendimento.

I testi sono mantenuti in `content/narrative.json` e `content/narrative-m05.json`; il primo contiene la cornice e i capitoli, il secondo le nove sequenze specifiche. `src/narrative.js` gestisce commenti e taccuino. Dati salvati corrotti, parametri fuori dominio e HTML nelle note sono gestiti dai controlli di validazione ed escaping; il codice personalizzato disabilita il commento del modello originale. Il taccuino non riceve né esegue codice R importato.

## Sfondo cosmico e lettura del codice

Il paesaggio laterale combina nebulose volumetriche, polveri scure, stelle distribuite nello spazio e tre galassie lontane a particelle. La scena è illustrativa: distanze, dimensioni e velocità non costituiscono una simulazione astrofisica. Le nebulose vengono renderizzate in WebGL integrando densità, emissione e assorbimento lungo i raggi della camera; a camera ferma si riutilizza il risultato. Il movimento della camera segue i pianeti e il comando **Pausa movimento**. Sui renderer software il pass volumetrico usa meno campioni e una risoluzione inferiore; senza WebGL rimane lo sfondo essenziale.

Tutti i 159 esperimenti espongono il proprio sorgente nel terminale R, con numeri di riga, commenti per istruzione, parametri sincronizzati e lettura per passi. Negli schermi ampi codice e risultati sono affiancati; nelle altre larghezze seguono l’ordine di lettura. **Modifica** apre l’editor esistente. Le spiegazioni del modello originale vengono sospese quando il programma è personalizzato. I passi guidano la lettura e non rappresentano l’esecuzione riga per riga di R.

**Scarica R completo** include parametri commentati, funzioni comuni, corpo del programma e comandi di esportazione. I commenti vengono aggiunti senza cambiare le istruzioni eseguite. Il terminale usa gli stessi caratteri Nimbus e LMMono del corso, senza dipendenze esterne. La vista è mantenuta in `src/code-terminal.js` e `src/code-terminal.css`; `src/cosmos.js` e `src/universe.js` gestiscono il paesaggio condiviso, mentre `src/cosmos-worker.js` genera il catalogo stellare.

## Briefing e audio di bordo

Alla prima visita della home un briefing in cinque schede presenta mappa, navigazione, laboratori, taccuino e indice testuale; ogni scheda incornicia l’elemento reale a cui si riferisce. Si chiude con Esc o «Salta» e si riapre dal piè di pagina con «Rivedi il briefing». Chi arriva da un link diretto entra subito nella pagina; sistemi, moduli e laboratori mostrano una sola volta un suggerimento di una riga.

L’audio è spento per impostazione predefinita. Si accende dalla prima scheda del briefing o dal pulsante nell’intestazione: tappeto sonoro, suoni dell’interfaccia, viaggio, arrivo e calcolo R sono sintetizzati nel browser con la Web Audio API, senza file audio e senza voce narrante. La scelta resta memorizzata nel browser.

## Soluzioni ragionate dei progetti

Tutti i progetti attualmente disponibili hanno un terminale con tre accessi: **Suggerimento**, **Soluzione guidata** e **Codice completo**. Le spiegazioni collegano preparazione dei dati, metodo, diagnostica e interpretazione; i limiti dipendono dalla specifica indagine.

Le cinque missioni su dati reali comprendono **23 passaggi eseguibili in R nel browser**. Ogni comando ricostruisce il prefisso del programma a partire dal campione verificato e dal seme: non mantiene una sessione nascosta fra due passaggi. I risultati intermedi possono contenere soltanto tabelle e statistiche. La soluzione completa produce figure, metriche e una lettura riferita ai parametri correnti. Modificando il codice si entra in una variante esplicita: il commento del modello originale rimane separato e il programma modificato è scaricabile. I pacchetti delle missioni includono `SOLUZIONE.txt`.

Le undici spedizioni P01–P11 comprendono **44 passaggi spiegati**, con sorgenti completi formattati, commentati e scaricabili. Si eseguono in **R/RStudio locale**, estraendo il progetto R della spedizione e salvando lo script nella sua cartella principale: producono file e P10 usa anche Git. Le istruzioni R dei derivati vengono confrontate con quelle degli originali; template, dati e presentazioni non cambiano.

Le 71 indagini dei mondi complementari comprendono **299 passaggi spiegati**, eseguibili nel browser con la stessa logica delle missioni; i pacchetti includono `SOLUZIONE.txt`. Le altre 17 destinazioni complementari ospitano le missioni su dati reali (cinque mondi pilota) e i quaderni dei pianeti compagni M01-c…M12-c.

Le guide sono mantenute in `content/solution-guides-research.json` e `content/course-solutions.json`; `scripts/prepare-course-solutions.R` genera il derivato formattato. La build ordinaria legge il derivato già incluso, senza richiedere R. Per rigenerare e verificare le soluzioni con R locale:

```sh
Rscript scripts/prepare-course-solutions.R
node scripts/prepare-solution-documents.mjs /tmp/geostat-solution-stages.json
Rscript scripts/check-solutions.R /tmp/geostat-solution-stages.json
Rscript scripts/check-course-solutions.R
npm run research:package
npm test
```

## Contenuti e funzioni

| Ambito | Disponibilità |
|---|---|
| Esperimenti interattivi | 159 attività distribuite nei 22 moduli |
| Percorso applicativo | 11 spedizioni, ciascuna articolata in tre fasi |
| Materiali del corso | 33 lezioni a tappe con presentazione PDF e progetto R: 22 moduli e 11 spedizioni |
| Programmi originali | 340 laboratori R e 20 laboratori Python |
| Esperimenti riproducibili | 159 programmi R autonomi, parametri e seme casuale espliciti |
| Esplorazione | Parametri modificabili, confronto fra due scenari, tabella dei risultati |
| Esportazione | Script R, figure SVG, dati CSV e configurazione JSON |
| Lettura | Percorso guidato, esplorazione libera, formalismo e codice |
| Accessibilità | Navigazione da tastiera, testo alternativo, formule vettoriali, pausa delle rotazioni |

Le simulazioni dichiarano le proprie ipotesi e impiegano dati sintetici. I risultati illustrano il comportamento dei metodi nelle condizioni specificate; l’applicazione a dati osservati richiede una valutazione del disegno di campionamento, della qualità delle misure e dell’adeguatezza del modello.

## Atlante scientifico: galassia, sistemi e pianeti

Il fondale 3D comprende nebulose volumetriche procedurali, una fascia galattica e galassie lontane a particelle. I dettagli e i limiti del collaudo sono in [docs/REVISIONE_4_2_0.md](docs/REVISIONE_4_2_0.md).

La navigazione parte da una galassia tridimensionale con quattro bracci e 1.200.000 stelle WebGL. I segmenti collegano le etichette a 22 punti stellari, ciascuno associato a un sistema. Un clic avvicina la camera e apre una stella con cinque pianeti esplorabili: in totale 110 mondi, di cui 22 destinazioni dei moduli. Nella stessa galassia cinque oggetti notevoli (buco nero, pulsar, fascia di asteroidi, cometa e binaria cataclismica) hanno scene WebGL2 con milioni di particelle e superfici ad alta risoluzione; sono descritti in [docs/OGGETTI_NOTEVOLI.md](docs/OGGETTI_NOTEVOLI.md).

Ogni sistema estrae una stella fra quattro esempi coerenti di sequenza principale F, G, K e M. Il seme iniziale è stabile; **Nuova configurazione** produce un’altra estrazione e conserva il suo identificatore nel collegamento, ad esempio `#sistema-M01?v=18`. Le schede riportano massa, raggio, temperatura e luminosità stellare; per i pianeti, semiasse maggiore, periodo orbitale, raggio, albedo, flusso e temperatura di equilibrio. Le relazioni fisiche e le ipotesi sono spiegate nella pagina, insieme alle fonti NASA.

Il clic su un pianeta apre un primo piano della superficie rotante e una scheda astronomica. **Localizza** identifica il mondo che ospita il modulo, mentre **Entra nel modulo** conduce agli esperimenti esistenti. La voce **Mappa stellare** usa lo stesso navigatore della home; l’indice testuale resta disponibile in `#catalogo`. I sistemi hanno collegamenti diretti `#sistema-M01` e analoghi.

I 22 pianeti del corso hanno richiami ciano e un doppio anello; gli 88 pianeti complementari hanno richiami ambra e un simbolo della disciplina. Le schede distinguono l’appartenenza al percorso dal livello didattico e indicano la preparazione consigliata. Tutti i mondi restano accessibili, senza blocchi.

Nei cinque mondi pilota **Avvia il mini-progetto** apre una delle missioni su dati osservati descritte di seguito; negli altri mondi complementari **Avvia l’indagine** apre l’indagine del mondo su dati sintetici. Nei giganti gassosi il pulsante diventa **Accedi all’osservatorio**. La sezione «Il sistema immaginario» conserva sei temi astronomici di contesto, il confronto dei cinque mondi esportabile in CSV, formule, ipotesi e fonti NASA/USGS. Il taccuino delle esplorazioni conserva risposte e autovalutazioni separatamente dal taccuino del corso; una visita non registra un completamento. Le annotazioni sono locali ed esportabili in JSON.

La galassia e i sistemi sono modelli illustrativi: raggi visivi e distanze non sono in scala. Le orbite circolari conservano i rapporti fra i periodi con un’unica scala temporale. Le superfici dei mondi immaginari sono procedurali; le tredici famiglie complementari dispongono di texture 2K e 4K per gli avvicinamenti WebGL desktop compatibili. Anche Terra è un nome convenzionale della destinazione didattica; i sistemi non sono un catalogo astronomico osservato.

WebGL usa sfere, particelle e texture locali, senza dipendenze grafiche esterne. Canvas 2D mantiene la proiezione tridimensionale, la selezione, le superfici rotanti e l’illuminazione stellare, con semplificazioni grafiche. I menu testuali funzionano anche senza renderer. Pausa e preferenza di movimento ridotto sono rispettate. Architettura e limiti sono descritti nella [guida dell’atlante](docs/ATLANTE_PLANETARIO.md).

## Missioni su dati osservati

L’atlante associa gli 88 mondi complementari a 13 famiglie originali e cinque gradi di difficoltà. Le **cinque missioni** si svolgono su cinque mondi pilota, uno per livello: M01-b, M03-b, M09-e, M14-c e M16-e. Altri 71 mondi hanno un’indagine propria su dati sintetici, descritta nella sezione successiva. I 22 pianeti del corso conservano la propria identità.

| Livello | Ambienti narrativi | Missione e archivio |
|---|---|---|
| L1 · Introduttivo | Gaia, temperato | Catalogo sismico USGS, California 2024 |
| L2 · Fondamentale | Oceanico, forestale, pianure | Diametro e albedo, NASA/JPL SBDB |
| L3 · Intermedio | Paludoso, desertico, artico | Ghiaccio artico, NOAA/NSIDC Sea Ice Index v4 |
| L4 · Avanzato | Roccioso, sterile, vulcanico | Brillamenti solari NOAA GOES, 2003 |
| L5 · Ricerca | Atmosfera corrosiva, gigante gassoso | Massa–raggio e verifica per sistema, NASA Exoplanet Archive |

L’ospitalità è una metafora didattica riferita all’esploratore umano, non un indice astronomico. Nei giganti gassosi si accede a un osservatorio orbitale. Le texture sono originali: 2K per la vista ordinaria e 4K caricate progressivamente negli avvicinamenti WebGL desktop compatibili; il rendering software e mobile conserva il livello 2K.

Ogni missione comprende prosa, formula con simboli e unità, controlli interattivi, codice R commentato, figure ggplot e un archivio `project.zip` autonomo. Dati, risposte originali e provenienza si trovano in `assets/research/<id>/`; i metadati didattici in `content/research-<id>.json`. Il motore verifica SHA-256 del CSV locale prima di eseguire R, senza interrogare API esterne durante la visita. La data di acquisizione e la selezione del campione sono esplicite.

Per rigenerare figure e verifiche con R, installare `ggplot2` e `jsonlite`, quindi eseguire `npm run research:check` e `npm run research:package`. Il controllo nativo verifica 7383 combinazioni iniziali ed estreme: 143 per le missioni, 185 per i casi di studio degli oggetti notevoli e 7055 per le indagini dei mondi; `qa/research-r.json` riporta ambiente e risultati. I dati vengono aggiornati soltanto con una nuova acquisizione documentata, mantenendo risposte originali, filtri e impronte.

Le annotazioni rimangono nel taccuino delle esplorazioni e non modificano il progresso del corso.

## Casi di studio degli oggetti notevoli

Ogni oggetto notevole ha, sotto la scena, un caso di studio statistico con la stessa struttura delle missioni: problema, controlli, codice R eseguibile nel browser, figure, soluzione ragionata e pacchetto `project.zip`. Le osservazioni sono sintetiche e provengono dai modelli fisici che disegnano le scene, per cui ogni stima può essere confrontata con il valore del modello.

| Oggetto | Dati sintetici | Metodo statistico |
|---|---|---|
| Fascia di Lapis | Semiassi, eccentricità e distanze di 3000 asteroidi | Conteggi nella finestra di una risonanza e nelle bande laterali, probabilità di Poisson, istogrammi |
| Binaria Diade | 468 misure di flusso in quattro notti | Periodogramma dei minimi quadrati con serie di Fourier, curva ripiegata, periodi alias |
| Pulsar Faro | 90 tempi di arrivo degli impulsi in due anni | Minimi quadrati pesati per il polinomio della fase, residui di temporizzazione |
| Cometa Clio | 160 magnitudini totali lungo un passaggio al perielio | Regressione della magnitudine ridotta sul logaritmo della distanza, selezione per regime fisico |
| Buco nero Erebo | 40 posizioni astrometriche di una stella dal 1995 al 2025 | Minimi quadrati non lineari con `optim`, errori dalla curvatura, propagazione alla massa |

I campioni sono generati da `scripts/objects/casi-studio.mjs` con semi fissi; ogni `provenance.json` riporta parametri del modello, passaggi della generazione e limiti. I metadati didattici si trovano in `content/research-oggetto-<nome>.json`, le guide alle soluzioni in `content/solution-guides-research.json`.

## Indagini dei mondi complementari

Settantuno mondi complementari hanno un’indagine propria: un problema geologico, un campione sintetico generato dallo scenario del mondo e il metodo del modulo che ospita il sistema. Ogni indagine segue la struttura delle missioni (problema, formula, controlli, codice R eseguibile nel browser, figure, soluzione ragionata e pacchetto `project.zip`) e dichiara i parametri del generatore, per cui le stime si possono confrontare con i valori veri. Le fonti citate descrivono il fenomeno reale sulla Terra o su altri corpi del Sistema solare e i metodi di analisi; le interpretazioni riportano i valori calcolati dal codice con i parametri iniziali e con le varianti indicate.

| Modulo | Problemi dei mondi |
|---|---|
| T00 · Calcolo scientifico | Portata di un fiume da una sezione misurata, energia solare di una giornata, carbonio organico del suolo, area di un paleoalveo sepolto |
| M01 · Dati e misura | Taratura di uno spettrometro portatile, sonde di temperatura della regolite |
| M02 · Programmare in R | Temperature delle fumarole, piogge giornaliere dei pluviometri, portata delle sorgenti |
| M03 · Visualizzazione | Metano disciolto nelle pozze palustri, granulometria delle dune lineari |
| M04 · Probabilità | Distacchi di iceberg, impatti di meteoroidi, esplosioni di un cratere |
| M05 · Stima e incertezza | Corrente a getto dal moto delle nubi, nitrati nelle acque costiere, erosione dei versanti boscati |
| M06 · Test di ipotesi | Argilla nei suoli dei terrazzi, spessore del ghiaccio marino misurato con due metodi, durezza del granito fresco e alterato |
| M07 · Regressione | Profondità e diametro dei crateri, altezza e diametro dei vulcani a scudo, concentrazione dei sedimenti e portata |
| M08 · Analisi multivariata | Sedimenti fluviali e substrato, morfometria dei bacini, chimica delle acque delle torbiere |
| M09 · Serie temporali | Abbassamento della falda nelle oasi, sollevamento misurato da una stazione GNSS |
| M10 · Previsione | Biossido di zolfo sopra le nubi, portata di un fiume, temperatura superficiale dell’oceano |
| M11 · Statistica spaziale | Biomassa forestale e validazione spaziale, granulometria di un mare di dune, spessore della neve sul ghiaccio marino |
| M12 · Raster e morfometria | Pendenze su granito e scisti, pendenze e risoluzione del modello del terreno, nubi alte nella banda del metano |
| M13 · Archivi sedimentari | Episodio secco di un lago, datazione fuori sequenza, crescita di una stalagmite, età della base di un loess |
| M14 · Estremi e rischio | Carico di neve di progetto, magnitudo con tempo di ritorno di 500 anni, dose di un evento di particelle |
| M15 · Riproducibilità | Rapporto CO₂/SO₂ di un bollettino vulcanico, acidità delle piogge, nitrati nei pozzi, densità apparente dei suoli |
| M16 · Classificazione | Noduli polimetallici, frane superficiali, alterazione idrotermale |
| M17 · Dati composizionali | Till e depositi glaciolacustri, ossidi maggiori delle lave, gas delle fumarole, metalli sotto il limite di rivelabilità |
| M18 · Dati direzionali | Venti nelle bande di nubi, paleocorrenti, orientazione dei clasti nel till, caduta degli alberi dopo una tempesta |
| M19 · Datazione radiometrica | Luminescenza di aliquote parzialmente sbiancate, datazioni al radiocarbonio, età di esposizione di una morena, zirconi di un tufo |
| M20 · Modelli lineari generalizzati | Frane per unità di versante, crateri su aree di conteggio diverse, terremoti e sollevamento in una caldera, fulmini di un gigante gassoso |
| M21 · Inferenza bayesiana | Piene storiche, torbiditi sismiche in conflitto con i segmenti analoghi, cicatrici da caduta massi, pozzi senza superamenti della soglia per l’arsenico |

Le specifiche sono in `scripts/worlds/spec/<modulo>.py` e i generatori in `scripts/worlds/generatori.R`; `sh scripts/worlds/aggiorna.sh [filtro]` rigenera scenari, campioni con impronta SHA-256, progetti, valori di riferimento e guide. `Rscript scripts/check-research.R mondo-M20` verifica i soli progetti indicati, senza aggiornare `qa/research-r.json`.

## Avvio rapido

Occorrono **Node.js 22 o successivo** e un browser aggiornato con JavaScript e WebAssembly. Node 22 e Ubuntu 24.04 costituiscono l’ambiente della pipeline GitHub; Python 3.12 serve anche ai controlli degli archivi, alla preparazione dei materiali e ai test Playwright. La consultazione del sito non richiede un’installazione locale di R.

Dopo aver estratto lo ZIP, aprire un terminale nella directory che contiene `package.json`:

```sh
npm ci --ignore-scripts
npm test
npm run test:dom
npm start
```

Aprire l’indirizzo locale stampato dal server, normalmente `http://127.0.0.1:4173/`. L’installazione npm riguarda gli strumenti di collaudo; la sola build usa le librerie standard di Node e può essere eseguita senza pacchetti npm:

```sh
npm run build
npm start
```

L’apertura diretta di `index.html` tramite `file://` non è supportata: moduli JavaScript, worker e risorse WebAssembly richiedono un server HTTP. Il server incluso ascolta soltanto sull’interfaccia locale ed è destinato allo sviluppo, non all’esposizione pubblica.

Il primo ingresso in un laboratorio scarica il motore R e i pacchetti dal medesimo sito; su una connessione lenta o un dispositivo con poca memoria può richiedere tempo. Durante l’avvio rimane disponibile una figura iniziale, esplicitamente distinta dal risultato ricalcolato. L’esecuzione viene interrotta dopo 60 secondi; il pulsante **Interrompi il calcolo** permette di riavviare il motore prima di tale limite.

## Pubblicazione su GitHub

Lo ZIP è un **repository sorgente completo**, non un file da caricare come pagina web. Estrarlo e trasferire il contenuto della cartella principale, comprese `.github`, `.gitignore` e `.nvmrc`, nella radice del repository GitHub. Non occorre pubblicare manualmente `dist/`: viene prodotto dalla pipeline.

Per un repository nuovo, dopo aver sostituito `OWNER` e `REPOSITORY` con i valori effettivi:

```sh
git init -b main
git add .
git commit -m "Initial release of GeoStat Lab"
git remote add origin https://github.com/OWNER/REPOSITORY.git
git push -u origin main
```

Per un repository già esistente, lavorare su un branch e aprire una pull request, preservando la cronologia. Date le dimensioni del corso e il numero dei file, è preferibile Git o GitHub Desktop al caricamento manuale via browser. Nessun file del pacchetto supera il limite ordinario di 100 MiB per singolo oggetto Git.

1. In **Settings → Pages**, selezionare **GitHub Actions** come sorgente di pubblicazione.
2. Verificare che GitHub Actions sia abilitato e avviare **Verify and publish GeoStat Lab**, oppure eseguire il push su `main` o `master`.
3. Controllare che build, audit delle dipendenze, verifiche matematiche e test Chromium terminino correttamente. La pubblicazione dipende dal loro successo.
4. In **Settings → Pages**, abilitare **Enforce HTTPS**, quando disponibile. Per un dominio personalizzato configurare e verificare DNS e certificato secondo la documentazione GitHub.
5. Attivare le protezioni del repository descritte in [DEPLOYMENT.md](DEPLOYMENT.md), inclusa la segnalazione privata delle vulnerabilità.

Il workflow ricava automaticamente l’URL da GitHub Pages; i percorsi relativi supportano sia il dominio principale sia una sottocartella di progetto. In `config/site.json` si possono specificare autore (`author`), nome del sito principale (`mainSiteName`) e indirizzi `mainSiteUrl`, `repositoryUrl` e `siteUrl`; i valori non vuoti devono essere URL HTTPS. La build GitHub sovrascrive URL del sito e repository con i valori della pubblicazione.

Il laboratorio M15_N17 dimostra come escludere un file `.env` da Git. Il suo unico file dimostrativo contiene esclusivamente `SEGNAPOSTO_NON_SEGRETO`: viene ricreato da `npm test` e verificato contro il manifesto originale, senza leggere credenziali o sostituire contenuti diversi. `vendor/` conserva i byte originali anche su sistemi con fine riga differenti.

All’interno dello ZIP, `SHA256SUMS.txt` riporta l’impronta di ogni file e `RELEASE.json` identifica la revisione sorgente.

Il pacchetto non include credenziali, cronologia Git, identificativi della pubblicazione privata o dipendenze npm installate. Il sito distribuito con GitHub Pages va considerato pubblico: non inserire dati riservati nei materiali, nei file di configurazione o nei sorgenti.

## Uso dei laboratori e riproducibilità

Nel **percorso guidato** si formula una previsione e si confronta il risultato con il modello; nell’**esplorazione libera** si osservano i cambiamenti prodotti dai parametri; in **Formalismo e codice** si ricostruiscono il ragionamento matematico e il programma. Il confronto conserva due configurazioni insieme alle rispettive figure.

Il seme controlla la generazione pseudocasuale. Il risultato comprende versione di R e ggplot2, valori dei parametri e programma utilizzato. L’esportazione JSON conserva il contesto dell’esperimento; la sua importazione accetta soltanto il formato e l’attività previsti. Un programma personalizzato importato richiede sempre la revisione e l’esecuzione esplicita dall’editor.

Gli script autonomi in `R/experiments/` comprendono le funzioni comuni necessarie a riprodurre l’esperimento. Per i laboratori del corso aprire invece `materiali/Corso_Geologia.Rproj` in RStudio: i relativi percorsi assumono `materiali/` come directory di lavoro. Le versioni effettivamente collaudate sono registrate nei manifesti; risultati ottenuti con versioni diverse possono presentare differenze numeriche o grafiche.

I CSV esportati neutralizzano le celle testuali che potrebbero essere interpretate come formule da un foglio elettronico, anteponendo un apostrofo. Le quantità numeriche negative restano numeriche. Per conservare esattamente un valore testuale che inizia con un segno di formula, utilizzare il JSON o il programma R.

## Architettura

| Percorso | Responsabilità |
|---|---|
| `src/` | Interfaccia, navigazione, grafica dei pianeti e gestione dei laboratori |
| `src/security.js` | Validazione di configurazioni, parametri, risultati, SVG e CSV |
| `src/html.js` | Escaping unico dell’HTML, template con escaping automatico e politica Trusted Types |
| `src/briefing.js`, `content/briefing.json` | Briefing della prima visita e suggerimenti, caricati su richiesta |
| `src/audio.js` | Audio sintetizzato con la Web Audio API, caricato soltanto dopo il consenso |
| `content/experiments.json` | Catalogo scientifico, codice e controlli dei 159 esperimenti |
| `content/catalogue.json` | Indice delle unità e dei materiali |
| `moduli/` | Scheda e contenuto strutturato di ciascuna unità |
| `materiali/` | Laboratori R e Python, dati e funzioni comuni |
| `R/` | Codice riproducibile dei nuovi esperimenti e tema grafico |
| `assets/` | Presentazioni e figure delle lezioni, texture e archivi scaricabili |
| `vendor/` | Distribuzioni locali di MathJax, webR e 23 pacchetti R, con licenze |
| `config/` | Configurazione del sito e politica di sicurezza della pagina |
| `security/` | Impronte delle dipendenze distribuite e requisiti Python con hash |
| `scripts/` | Build, verifica, server locale e preparazione della consegna |
| `tests/` | Test funzionali, matematici e di regressione della sicurezza |
| `.github/` | CI, pubblicazione Pages, CodeQL e Dependabot |
| `docs/` e `qa/` | Documentazione e rapporti di verifica |
| `dist/` | Output generato, escluso dal repository e dallo ZIP sorgente; comprende `percorso/`, una pagina testuale senza script per ogni modulo |

Il browser carica il catalogo, apre il laboratorio selezionato e avvia R in un worker. Parametri e codice producono tabelle, riepiloghi e figure ggplot2; l’interfaccia verifica il formato prima di mostrarli. Appunti e progresso restano nel `localStorage` del dispositivo. Non sono presenti backend applicativo, database, account degli studenti, analytics o servizi di caricamento dei loro dati.

## Sicurezza e modello di fiducia

La versione 3.1 introduce verifiche agli ingressi, controlli sui risultati e protezioni della distribuzione. La [documentazione di sicurezza](docs/SICUREZZA.md) descrive minacce, controlli, prove e limitazioni; [SECURITY.md](SECURITY.md) disciplina la segnalazione delle vulnerabilità.

| Superficie | Protezione implementata |
|---|---|
| URL e JSON importati | Formato, dimensioni, profondità, chiavi ammesse, tipi e domini dei parametri |
| Codice R personalizzato | Revisione esplicita prima dell’esecuzione; ricalcolo automatico disattivato all’importazione |
| Pagina web | Escaping centralizzato, CSP senza JavaScript inline o `unsafe-eval`, Trusted Types obbligatori per HTML e URL di script, SRI su script, stili e dati caricati su richiesta |
| Risultati R | Contratto strutturale, limiti di righe, colonne, figure e dimensione |
| SVG scaricabili | Elementi grafici ammessi; rifiuto di script, eventi, contenuti HTML e riferimenti esterni |
| CSV | Neutralizzazione delle celle testuali interpretabili come formule |
| Calcoli e memoria | Interruzione manuale, scadenza del calcolo, limiti dell’output, eliminazione delle richieste obsolete |
| Server di sviluppo | Lettura soltanto, loopback, controllo Host, percorsi e symlink, MIME e header di sicurezza |
| Dipendenze | Versioni e hash, verifica dei file vendorizzati, lockfile npm e installazione senza lifecycle script |
| CI | Azioni dirette fissate a SHA, permessi minimi, separazione tra verifica e pubblicazione, diagnostica e aggiornamenti Dependabot |

**Confine di fiducia.** L’editor serve a eseguire programmi R intenzionalmente scelti dallo studente. Un worker non equivale a un sistema per analizzare codice ostile: non incollare programmi di provenienza sconosciuta e non usare dati sensibili. Il runtime Emscripten richiede valutazione dinamica di JavaScript nel worker; tale eccezione è separata dalla politica più restrittiva del documento principale.

**Hosting.** La CSP presente nell’HTML opera anche su GitHub Pages. Gli header HTTP aggiuntivi, compresi anti-framing e restrizioni del worker, richiedono invece un hosting o un proxy che li supporti: il solo file `_headers` non li attiva su GitHub Pages. La build produce `_headers` per piattaforme compatibili. Un dominio dedicato evita di condividere l’origine con altre applicazioni; WAF, protezione DDoS, TLS e sicurezza dell’account GitHub appartengono alla configurazione dell’infrastruttura.

Non viene dichiarata un’immunità agli attacchi, né una certificazione OWASP. L’audit npm copre le dipendenze npm conosciute dal registro alla data dell’esecuzione; non sostituisce il monitoraggio di R, WebAssembly, MathJax, browser e provider.

## Verifiche e manutenzione

| Comando | Verifica |
|---|---|
| `npm test` | Test Node, lint, ordine delle dipendenze fra script, build, copertura dei materiali, protocollo HTTP e controlli di sicurezza |
| `npm run lint` | ESLint, Stylelint e Prettier; il numero di funzioni oltre la complessità 15 non può aumentare (`qa/lint-baseline.json`) |
| `npm run check:modules` | Ogni variabile globale letta durante il caricamento è definita da uno script precedente in `index.html` |
| `npm run coverage` | Copertura dei sorgenti di `src/` raggiunta dai test Node |
| `node scripts/characterize-routes.mjs` | Istantanee jsdom di 32 rotte, da confrontare prima e dopo un refactoring |
| `npm run test:consistency` | Coerenza editoriale, schede dei moduli, copie del catalogo, archivi scaricabili e collegamenti locali |
| `npm run test:dom` | Navigazione, 1.730 espressioni matematiche, compatibilità SVG e blocco dell’esecuzione automatica del codice importato |
| `npm run test:security` | Regressioni degli ingressi e controllo di dipendenze, CSP, SRI e workflow; richiede `dist/` aggiornato |
| `npm audit --audit-level=high` | Vulnerabilità note delle dipendenze npm; richiede rete |
| `npm run test:browser` | Test Chromium, esecuzione R, navigazione e diagnostica; richiede l’ambiente Python previsto |
| `npm run labs:check` | Controlli scientifici R e invarianti, in un ambiente R nativo predisposto |

Installazione dei soli strumenti browser su Ubuntu 24.04 con Python 3.12:

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --require-hashes --only-binary=:all: -r security/requirements.txt
python3 -m playwright install --with-deps chromium
npm run test:browser
```

I test browser producono schermate, esito JSON e una traccia in `qa/browser/`; GitHub conserva la diagnostica per sette giorni anche quando il collaudo fallisce. CodeQL è configurato per repository pubblici; nei repository privati richiede il relativo servizio GitHub e l’abilitazione esplicita tramite variabile `ENABLE_PRIVATE_CODEQL=true`.

Dependabot propone aggiornamenti settimanali. Ogni modifica a webR, ai pacchetti R, alla CSP o a MathJax richiede un nuovo collaudo dei calcoli e delle formule, oltre all’aggiornamento motivato dei manifesti. Le impronte non devono essere rigenerate automaticamente per far passare una verifica fallita. Il controllo sistematico corrente è documentato in [docs/REVISIONE_4_1_0.md](docs/REVISIONE_4_1_0.md), quello della qualità del codice in [docs/REVISIONE_4_0_0.md](docs/REVISIONE_4_0_0.md); le correzioni precedenti sono in [CHANGELOG.md](CHANGELOG.md); i rapporti storici conservano la propria data e il proprio ambito.

## Moduli e spedizioni

| Codice | Unità didattica | Tappe | Materiali |
|---|---|---:|---|
| T00 | [Dal codice al calcolo scientifico](moduli/T00/README.md) | 66 tappe | [PDF](assets/lezioni/T00/T00_Basalto.pdf) · [Progetto R](assets/lezioni/T00/Basalto_T00_progetto_R.zip) |
| M01 | [Pensare con i dati](moduli/M01/README.md) | 84 tappe | [PDF](assets/lezioni/M01/R_analisi_dati_completa.pdf) · [Progetto R](assets/lezioni/M01/Terra_M01_progetto_R.zip) |
| M02 | [R e gestione dei dati](moduli/M02/README.md) | 82 tappe | [PDF](assets/lezioni/M02/Tellus_M02_gestione_dati.pdf) · [Progetto R](assets/lezioni/M02/Tellus_M02_progetto_R.zip) |
| M03 | [Descrivere e visualizzare i dati](moduli/M03/README.md) | 79 tappe | [PDF](assets/lezioni/M03/Iride_M03_descrivere_visualizzare.pdf) · [Progetto R](assets/lezioni/M03/Iride_M03_progetto_R.zip) |
| M04 | [Probabilità, variabilità e simulazione](moduli/M04/README.md) | 81 tappe | [PDF](assets/lezioni/M04/Aurea_M04_probabilita_simulazione.pdf) · [Progetto R](assets/lezioni/M04/Aurea_M04_progetto_R.zip) |
| M05 | [Campionamento, stima e incertezza](moduli/M05/README.md) | 109 tappe | [PDF](assets/lezioni/M05/Pelago_M05_campionamento_stima.pdf) · [Progetto R](assets/lezioni/M05/Pelago_M05_progetto_R.zip) |
| M06 | [Confrontare gruppi e valutare ipotesi](moduli/M06/README.md) | 93 tappe | [PDF](assets/lezioni/M06/Gemina_M06_confronti_ipotesi.pdf) · [Progetto R](assets/lezioni/M06/Gemina_M06_progetto_R.zip) |
| M07 | [Relazioni tra variabili e regressione](moduli/M07/README.md) | 100 tappe | [PDF](assets/lezioni/M07/Annula_M07_regressione.pdf) · [Progetto R](assets/lezioni/M07/Annula_M07_progetto_R.zip) |
| M08 | [Analisi multivariata dei campioni](moduli/M08/README.md) | 108 tappe | [PDF](assets/lezioni/M08/Polychroma_M08_multivariata.pdf) · [Progetto R](assets/lezioni/M08/Polychroma_M08_progetto_R.zip) |
| M09 | [Serie temporali ambientali](moduli/M09/README.md) | 106 tappe | [PDF](assets/lezioni/M09/Borealis_M09_serie_temporali.pdf) · [Progetto R](assets/lezioni/M09/Borealis_M09_progetto_R.zip) |
| M10 | [Previsione e progetto statistico](moduli/M10/README.md) | 110 tappe | [PDF](assets/lezioni/M10/Futura_M10_previsione_progetto.pdf) · [Progetto R](assets/lezioni/M10/Futura_M10_progetto_R.zip) |
| M11 | [Statistica spaziale](moduli/M11/README.md) | 110 tappe | [PDF](assets/lezioni/M11/Locus_M11_statistica_spaziale.pdf) · [Progetto R](assets/lezioni/M11/Locus_M11_progetto_R.zip) |
| M12 | [Raster, telerilevamento e morfometria](moduli/M12/README.md) | 110 tappe | [PDF](assets/lezioni/M12/Tessera_M12_raster_telerilevamento_morfometria.pdf) · [Progetto R](assets/lezioni/M12/Tessera_M12_progetto_R.zip) |
| M13 | [Cronologie e archivi sedimentari](moduli/M13/README.md) | 63 tappe | [PDF](assets/lezioni/M13/M13_Strata.pdf) · [Progetto R](assets/lezioni/M13/Strata_M13_progetto_R.zip) |
| M14 | [Estremi, pericolosità e rischio](moduli/M14/README.md) | 66 tappe | [PDF](assets/lezioni/M14/M14_Ignis.pdf) · [Progetto R](assets/lezioni/M14/Ignis_M14_progetto_R.zip) |
| M15 | [Riproducibilità e progetto di analisi](moduli/M15/README.md) | 58 tappe | [PDF](assets/lezioni/M15/M15_Argenta.pdf) · [Progetto R](assets/lezioni/M15/Argenta_M15_progetto_R.zip) |
| M16 | [Classificazione e validazione](moduli/M16/README.md) | 62 tappe | [PDF](assets/lezioni/M16/M16_Prisma.pdf) · [Progetto R](assets/lezioni/M16/Prisma_M16_progetto_R.zip) |
| M17 | [Dati composizionali](moduli/M17/README.md) | 32 tappe | [PDF](assets/lezioni/M17/M17_Simplex.pdf) · [Progetto R](assets/lezioni/M17/Simplex_M17_progetto_R.zip) |
| M18 | [Dati direzionali](moduli/M18/README.md) | 32 tappe | [PDF](assets/lezioni/M18/M18_Azimut.pdf) · [Progetto R](assets/lezioni/M18/Azimut_M18_progetto_R.zip) |
| M19 | [Datazione radiometrica](moduli/M19/README.md) | 32 tappe | [PDF](assets/lezioni/M19/M19_Isocrona.pdf) · [Progetto R](assets/lezioni/M19/Isocrona_M19_progetto_R.zip) |
| M20 | [Modelli lineari generalizzati](moduli/M20/README.md) | 32 tappe | [PDF](assets/lezioni/M20/M20_Numerus.pdf) · [Progetto R](assets/lezioni/M20/Numerus_M20_progetto_R.zip) |
| M21 | [Inferenza bayesiana](moduli/M21/README.md) | 32 tappe | [PDF](assets/lezioni/M21/M21_Credentia.pdf) · [Progetto R](assets/lezioni/M21/Credentia_M21_progetto_R.zip) |
| P01 | [Geometria dei pori e permeabilità](moduli/P01/README.md) | 31 tappe | [PDF](assets/lezioni/P01/P01_Pori.pdf) · [Progetto R](assets/lezioni/P01/Spedizione_P01_progetto_R.zip) |
| P02 | [Foraminiferi, coppe e campagne](moduli/P02/README.md) | 32 tappe | [PDF](assets/lezioni/P02/P02_Foraminiferi.pdf) · [Progetto R](assets/lezioni/P02/Spedizione_P02_progetto_R.zip) |
| P03 | [Il Nilo: livelli e dipendenza temporale](moduli/P03/README.md) | 31 tappe | [PDF](assets/lezioni/P03/P03_Nilo.pdf) · [Progetto R](assets/lezioni/P03/Spedizione_P03_progetto_R.zip) |
| P04 | [Un geyser: associazione e previsione](moduli/P04/README.md) | 31 tappe | [PDF](assets/lezioni/P04/P04_Geyser.pdf) · [Progetto R](assets/lezioni/P04/Spedizione_P04_progetto_R.zip) |
| P05 | [CO₂: tendenza e calendario stagionale](moduli/P05/README.md) | 32 tappe | [PDF](assets/lezioni/P05/P05_CO2.pdf) · [Progetto R](assets/lezioni/P05/Spedizione_P05_progetto_R.zip) |
| P06 | [Dai campioni alla validazione spaziale](moduli/P06/README.md) | 27 tappe | [PDF](assets/lezioni/P06/P06_Validazione.pdf) · [Progetto R](assets/lezioni/P06/Spedizione_P06_progetto_R.zip) |
| P07 | [Terreno, pendenze e sintesi territoriali](moduli/P07/README.md) | 27 tappe | [PDF](assets/lezioni/P07/P07_Terreno.pdf) · [Progetto R](assets/lezioni/P07/Spedizione_P07_progetto_R.zip) |
| P08 | [Collocare nel tempo il massimo di un proxy](moduli/P08/README.md) | 28 tappe | [PDF](assets/lezioni/P08/P08_Proxy.pdf) · [Progetto R](assets/lezioni/P08/Spedizione_P08_progetto_R.zip) |
| P09 | [Un livello raro e la sua incertezza](moduli/P09/README.md) | 26 tappe | [PDF](assets/lezioni/P09/P09_Livelli.pdf) · [Progetto R](assets/lezioni/P09/Spedizione_P09_progetto_R.zip) |
| P10 | [Un’analisi ricostruibile e verificabile](moduli/P10/README.md) | 26 tappe | [PDF](assets/lezioni/P10/P10_Ricostruibile.pdf) · [Progetto R](assets/lezioni/P10/Spedizione_P10_progetto_R.zip) |
| P11 | [Classificare nuove stazioni sintetiche](moduli/P11/README.md) | 27 tappe | [PDF](assets/lezioni/P11/P11_Stazioni.pdf) · [Progetto R](assets/lezioni/P11/Spedizione_P11_progetto_R.zip) |

## Documentazione

- [DEPLOYMENT.md](DEPLOYMENT.md): pubblicazione, impostazioni GitHub e rollback.
- [SECURITY.md](SECURITY.md): gestione e segnalazione delle vulnerabilità.
- [CONTRIBUTING.md](CONTRIBUTING.md): modifiche al codice e ai contenuti scientifici.
- [CHANGELOG.md](CHANGELOG.md): registro delle versioni.
- [docs/SICUREZZA.md](docs/SICUREZZA.md): modello di minaccia e controlli.
- [docs/REVISIONE_4_1_0.md](docs/REVISIONE_4_1_0.md): impianto grafico, impaginazione, briefing e audio, con misure prima e dopo.
- [docs/REVISIONE_4_0_0.md](docs/REVISIONE_4_0_0.md): qualità del codice, prestazioni, accessibilità e controllo finale del pacchetto.
- [docs/REVISIONE_3_9_1.md](docs/REVISIONE_3_9_1.md): controllo sistematico di coerenza, correzioni e limiti della copertura.
- [docs/REVISIONE_3_2_2.md](docs/REVISIONE_3_2_2.md): rilievi, correzioni, verifiche e limiti della revisione 3.2.2.
- [docs/CORREZIONE_LAYOUT_3_1_2.md](docs/CORREZIONE_LAYOUT_3_1_2.md): correzione mobile e verifiche della versione 3.1.2.
- [docs/CONSOLIDAMENTO_3_1_1.md](docs/CONSOLIDAMENTO_3_1_1.md): revisione delle stratificazioni e collaudo della versione 3.1.1.
- [docs/COLLAUDO_SICUREZZA.md](docs/COLLAUDO_SICUREZZA.md): rapporto storico della revisione di sicurezza 3.1.0.
- [docs/LABORATORI_INTERATTIVI.md](docs/LABORATORI_INTERATTIVI.md): struttura didattica degli esperimenti.
- [docs/ARCHITETTURA.md](docs/ARCHITETTURA.md): organizzazione e aggiornamento dei contenuti.
- [docs/ATLANTE_PLANETARIO.md](docs/ATLANTE_PLANETARIO.md): grafica, navigazione e movimento.

## Licenze, provenienza e attribuzioni

I materiali didattici originali sono distribuiti con licenza [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/): attribuzione obbligatoria, nessun uso commerciale, opere derivate con la stessa licenza. Il codice sorgente è distribuito con licenza [PolyForm Noncommercial 1.0.0](LICENSE-CODE.md), che consente l’uso non commerciale e quello delle istituzioni educative e di ricerca. Condizioni, ripartizione ed esclusioni sono in [LICENSE.md](LICENSE.md). Le licenze delle componenti software, dei caratteri e delle texture di terzi sono indicate in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) e incluse nei rispettivi percorsi. Per webR e i pacchetti R sono riportati anche i riferimenti ai sorgenti corrispondenti.

L’organizzazione autonoma dei moduli riprende l’impostazione di [QuantumLab_Public](https://github.com/marzione00/QuantumLab_Public). I suoi programmi e contenuti non sono incorporati nel progetto. I pianeti hanno funzione illustrativa: superfici e velocità di rotazione non rappresentano osservazioni astronomiche.
