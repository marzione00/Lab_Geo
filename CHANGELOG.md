# Registro delle modifiche

## Modifiche successive alla 4.2.0

- Manutenzione delle dipendenze proposte da Dependabot (#1–#5, #8, #9, #15): azioni di GitHub fissate per SHA alle versioni con Node 24 (setup-python 7.1.0, configure-pages 6.0.0, upload-artifact 7.0.2, upload-pages-artifact 5.0.0, deploy-pages 5.0.1, con SHA verificati sui tag), jsdom 31.0.1 e Playwright 1.65.2 con gli hash dei wheel PyPI (verificato quello per Linux x86_64). jsdom 31 elimina `ResourceLoader`: `tests/dom.mjs` e `scripts/characterize-routes.mjs` servono i file di `dist` con `requestInterceptor`.
- Vista dei sistemi con WebGL su hardware lento: dopo la riduzione del volume della nebulosa, se i fotogrammi restano lenti, la risoluzione di disegno scende in due passi (72% e 50%) e il renderer 3D resta attivo; ogni passo riavvia il controllo dei fotogrammi. Con la CPU rallentata di quattro volte la mediana degli intervalli scende da 100–117 ms a 83 ms. La prova in Chromium sulla fluidità della vista, finora instabile sulle macchine virtuali di GitHub Actions, guadagna margine.
- Manutenzione: dipendenze di sviluppo aggiornate (axe-core 4.14.1, stylelint 18.1.0, stylelint-config-standard 41.1.0), con lint, prove Node, DOM e Chromium superate. Nella lettura dei risultati delle indagini dei mondi il segnaposto `[[o.chiave]]` riporta l’etichetta dell’opzione scelta, usata nei mondi di M20 e M21, e i valori calcolati compaiono senza spazi iniziali; `tests/research.test.mjs` verifica che ogni segnaposto delle letture corrisponda a un controllo o a una grandezza calcolata. `tests/browser.py` legge il numero di moduli, sistemi ed esperimenti dai cataloghi.
- Indagini dei mondi complementari, al posto delle cinque missioni condivise per livello: 71 mondi hanno un problema geologico, un campione sintetico e una soluzione ragionata propri; i cinque mondi pilota M01-b, M03-b, M09-e, M14-c e M16-e conservano le missioni su dati reali e i pianeti compagni M01-c…M12-c i quaderni e i notebook delle lezioni. Ogni indagine usa il metodo del modulo ospite (per esempio media pesata, MSWD ed esclusione degli scarti per M19, regressione di Poisson con esposizione, sovradispersione e quasi-Poisson per M20, distribuzioni coniugate, distribuzione a priori dalle unità analoghe, griglia e algoritmo di Metropolis per M21), dichiara i parametri del generatore, cita fonti verificate sul fenomeno reale e riporta nelle interpretazioni i valori calcolati dal codice. Specifiche in `scripts/worlds/spec/<modulo>.py`, generatori in `scripts/worlds/generatori.R`, campioni da `scripts/worlds/genera.R` con semi fissi e impronta SHA-256, valori di riferimento da `scripts/worlds/valori.R`; `sh scripts/worlds/aggiorna.sh [filtro]` rigenera l’intera catena. La build scrive l’indice in `assets/research-data.js` e il testo completo di ogni mondo in `assets/worlds/<mondo>.js`, caricato con la pagina e protetto da SRI. `scripts/check-research.R` accetta un filtro sugli identificatori e verifica 7055 combinazioni dei parametri dei mondi; 299 passaggi delle soluzioni ragionate sono eseguiti da `scripts/check-solutions.R`; prove in `tests/research.test.mjs`, `tests/solutions.test.mjs` e `tests/dom.mjs`.
- Casi di studio statistici per i cinque oggetti notevoli, nella sezione «Dalla scena ai dati» di ogni pagina `#oggetto-*`: lacune di Kirkwood nei semiassi di 3000 asteroidi di Lapis (conteggio nella finestra della risonanza contro le bande laterali, probabilità di Poisson, confronto con le distanze istantanee), periodo ed eclisse di Diade da quattro notti di fotometria (periodogramma dei minimi quadrati con serie di Fourier, curva ripiegata, massimo a metà periodo), temporizzazione degli impulsi di Faro (polinomio della fase con minimi quadrati pesati, periodo e sua derivata, età caratteristica, campo di dipolo, rumore di temporizzazione), legge di attività della cometa Clio (regressione della magnitudine ridotta sul logaritmo della distanza, selezione per regime fisico e per ramo dell’orbita) e massa di Erebo dall’orbita di una stella (sette elementi orbitali stimati con `optim`, errori dalla curvatura, peso della distanza). Le osservazioni sintetiche sono generate dai modelli delle scene con `scripts/objects/casi-studio.mjs`, con semi fissi e provenienza in `assets/research/oggetto-*/provenance.json`; ogni caso offre controlli, codice R eseguibile nel browser, soluzione ragionata con lettura dei risultati, figure verificate su 185 combinazioni dei parametri e pacchetto `project.zip`. Il taccuino delle esplorazioni accetta tutte le 88 destinazioni complementari, prima limitate a 68.
- Nuovo modulo M21 Credentia, «Inferenza bayesiana»: lezione a tappe di 32 pagine (teorema di Bayes su una griglia per il tasso eruttivo di un vulcano, intervallo esatto di Garwood, distribuzione gamma coniugata stimata da quattordici vulcani analoghi con la binomiale negativa marginale, intervalli a code uguali e di massima densità, probabilità predittiva di un’eruzione in cinquant’anni, beta-binomiale per la frazione esplosiva, sensibilità alla distribuzione a priori e controllo predittivo a priori, tempi di riposo di Weibull con dato censurato e algoritmo di Metropolis verificato su griglia, diagnostica della catena), quattro esperimenti nel browser (`m21-registro`, `m21-copertura`, `m21-priori`, `m21-metropolis`) con scenari A e B, dati sintetici generati da `R/genera_dati.R`, spiegazioni estese di tutte le tappe, approfondimento e sistema Pistis con il pianeta Credentia nell’atlante.
- Nuovo modulo M20 Numerus, «Modelli lineari generalizzati»: lezione a tappe di 32 pagine (limiti della retta per i conteggi, componente casuale, predittore lineare e legame, modello di Poisson con offset della superficie, minimi quadrati pesati ripetuti verificati contro `glm`, rapporti fra tassi, devianza e test del rapporto di verosimiglianza, frequenze osservate e attese, dispersione di Pearson e quasi-Poisson, binomiale negativa stimata con `optim`, regressione logistica per il conteggio per punti, errore di conteggio ed errore di campione), quattro esperimenti nel browser (`m20-lineare`, `m20-offset`, `m20-dispersione`, `m20-punti`) con scenari A e B, dati sintetici generati da `R/genera_dati.R`, spiegazioni estese di tutte le tappe, approfondimento e sistema Tiche con il pianeta Numerus nell’atlante.
- Nuovo modulo M19 Isocrona, «Datazione radiometrica»: lezione a tappe di 32 pagine (legge del decadimento e costante di ${}^{87}$Rb raccomandata da IUPAC-IUGS, età modello e rapporto iniziale, isocrona Rb-Sr, minimi quadrati ordinari e regressione di York, MSWD e soglia di Wendt e Carl, dispersione in eccesso e scalatura delle incertezze, incertezza della costante di decadimento, media pesata delle date di zirconi e granulo ereditato, confronto fra età Rb-Sr e U-Pb), quattro esperimenti nel browser (`m19-modello`, `m19-york`, `m19-mswd`, `m19-media`) con scenari A e B, dati sintetici generati da `R/genera_dati.R`, regressione di York in `R/york.R` verificata sui dati di Pearson, spiegazioni estese di tutte le tappe, approfondimento e sistema Eone con il pianeta Isocrona nell’atlante.
- Nuovo modulo M18 Azimut, «Dati direzionali»: lezione a tappe di 32 pagine (media vettoriale e lunghezza media risultante, rose a settori di uguale area, distribuzione di von Mises e stima della concentrazione, test di Rayleigh e sua potenza, angoli raddoppiati per dati assiali e famiglie di fratture, proiezione equivalente, media e cono di confidenza di Fisher con il confronto con il dipolo assiale geocentrico, tensore di orientazione e asse di una piega), quattro esperimenti nel browser (`m18-media`, `m18-rayleigh`, `m18-assiali`, `m18-fisher`) con scenari A e B, quattro file di dati sintetici generati da `R/genera_dati.R`, spiegazioni estese di tutte le tappe, approfondimento con diciotto fonti e sistema Zefiro con il pianeta Azimut nell’atlante.
- Diagrammi TikZ delle lezioni M17 e M18 con ancore dei nodi esplicite: incluse nelle slide dentro un nodo con `anchor=north west` e `inner sep=0`, le figure ereditavano queste opzioni e mostravano testi spostati.
- Nuovo modulo M17 Simplex, «Dati composizionali»: lezione a tappe di 32 pagine (chiusura e correlazione spuria, log-rapporti alr, clr e bilanci, distanza di Aitchison, centro composizionale, matrice di variazione e biplot, zeri e sostituzione moltiplicativa, bilanci come predittori), quattro esperimenti nel browser (`m17-chiusura`, `m17-distanze`, `m17-centro`, `m17-zeri`) con scenari A e B, spiegazioni estese di tutte le tappe e approfondimento. Dati sintetici in `lezioni/M17_Simplex/dati/composizioni_v1.csv`, generati da `R/genera_dati.R`; figure e controlli numerici in `R/M17_figure.R`; frammenti eseguiti in webR. Nuovo sistema stellare Proteo nell’atlante, con texture del pianeta generata da `scripts/bake-planets-webgl.py` (stesso shader di `scripts/bake-planets.py`, eseguito con WebGL in Chromium). Strumenti di edizione: `lezioni/Edizione_M17-M21/genera.py` scrive il sorgente Beamer dalla specifica della lezione, `scenari.R` esegue gli scenari degli esperimenti, `scripts/labs/aggiungi_esperimenti.py` aggiunge le attività al catalogo pubblicato e la loro fonte editoriale in `content/prose-estensioni.json`. L’importatore riconosce anche le legature ff, ffi e ffl nel testo dei PDF.
- Approfondimenti per tutte le 28 lezioni (`#approfondimento-<modulo>`, testi in `content/approfondimenti/`): fenomeno, origine dei dati e storia dei metodi, con collegamenti alle tappe, calcoli di controllo in R e fonti verificate. Per T00 e M01-M16, fra gli altri temi: scale granulometriche e quantili campionari, Rutherford e Geiger e Bortkiewicz, Gy e Neyman, Schuster e Fisher, Gutenberg e Richter e Galton, Hotelling e Ward, Yule e Granger e Newbold, Richardson e le competizioni M, geodesia e MAUP, Landsat e NDVI, varve e cronologia orbitale, il modello di van Dantzig e i superamenti di soglia, aritmetica finita, impronte e generatori pseudo-casuali, Finley, Brier e convalida spaziale. La pagina testuale di ogni modulo include l’approfondimento; `tests/dom.mjs` visualizza ogni approfondimento e ne compone le formule; `scripts/check-dist.mjs` non cerca nella distribuzione i collegamenti assoluti delle pagine testuali.
- Oggetti notevoli della galassia, con pagine `#oggetto-*`, marcatori nella mappa e schede sotto la mappa: il buco nero Erebo (cielo e disco deviati lungo geodetiche di Schwarzschild calcolate in un worker, immagini primaria, secondaria e terziaria, Doppler e spostamento gravitazionale, getti e corona, fino a 4,5 milioni di particelle), la pulsar Faro (plasma sulle linee di dipolo, fasci, cilindro di luce, foglio di corrente del vento, profilo degli impulsi per la direzione della camera), la fascia di Lapis (orbite kepleriane con lacune di Kirkwood, Hilda e Troiani, asteroide di 327.680 triangoli con ombre), la cometa Clio (grani integrati sotto la gravità ridotta dalla pressione di radiazione, coda di ioni, nucleo a due lobi con getti) e la binaria Diade (lobo di Roche calcolato come equipotenziale critica, flusso da L1, disco con punto caldo sul bordo, curva di luce con gobba orbitale ed eclisse). Motore WebGL2 con HDR, bloom e tone mapping in `src/objects-engine.js`; texture 4K e 2K della regolite e della crosta cometaria generate da `scripts/bake-objects.py`; valori e fonti in `src/objects-model.js` e `docs/OGGETTI_NOTEVOLI.md`; prove in `tests/objects.test.mjs` e `tests/dom.mjs`. `GeoUniverse.draw` accetta il framebuffer di destinazione.
- Due licenze: materiali didattici CC BY-NC-SA 4.0, codice PolyForm Noncommercial 1.0.0 (`LICENSE-CODE.md`, con la riga Required Notice nelle intestazioni del codice R); esclusioni delle componenti di terzi in `LICENSE.md`; avviso nel piè di pagina, nelle pagine testuali e in `package.json`.
- Codice R degli esperimenti senza interruzioni di riga dentro le parentesi quadre: `scripts/labs/format-code.R` ricongiunge e riavvolge le righe e verifica che il programma analizzato resti identico; 15 esperimenti riformattati.
- Lezione Pelago (M05) a tappe: 109 tappe, una per slide, con la slide ricomposta in un pannello del sito (colonne, formule, 107 figure compilate dal sorgente TikZ), codice R eseguibile nel browser (`GeoREngine.runSnippet`) e laboratori con i parametri del codice; spiegazioni estese per le tappe 16-25; codice di tappa «Sul sito: Pelago · N» nel PDF e nel sorgente; quaderno di nove esercizi con verifica degli indicatori sul pianeta compagno Nereide c. Importatore in `scripts/lessons/`, prove in `tests/lessons.test.mjs` e `tests/dom.mjs`.
- Lezioni a tappe per tutte le diciassette presentazioni (T00, M01-M16): 1487 tappe, 1165 figure e 864 file di codice; codice di tappa nei PDF distribuiti. L’importatore legge anche il modello di T00 e M13-M16 (colonne `\Colonna`, diagrammi in file separati, riquadri con il codice e con l’uscita registrata, laboratori del piè di pagina con i parametri degli scenari A e B, script R6 dei materiali); i rimandi fra slide diventano collegamenti alle tappe e gli indirizzi del sito diventano relativi. La compilazione controlla collegamenti, figure e file delle lezioni.
- Uscite attese registrate in webR (`scripts/lessons/verify_webr.py`); i frammenti con pacchetti non disponibili nel browser conservano l’uscita di R sul computer. Nel codice delle tappe messaggi, avvisi ed errori compaiono nell’uscita (webR non li inoltrava al sink dei messaggi) e `help()` mostra la pagina di documentazione come testo. La compilazione del sito conserva il preludio dei frammenti (`R/stato_lezione.R` per M10-M12), prima sostituito da `setup.R`.
- Spiegazioni estese per tutte le tappe di Pelago (2-109), in prosa continua nello stesso riquadro del testo della slide; i valori citati sono calcolati in `content/lezioni/M05-valori.R`.
- Spiegazioni estese per tutte le tappe di Terra (2-84), con i valori calcolati in `content/lezioni/M01-valori.R` sui dati del progetto e sulle serie Meteostat di Roma Ciampino.
- Spiegazioni estese per tutte le tappe di Tellus (2-82), con i valori calcolati in `content/lezioni/M02-valori.R` sui file del progetto (provini, fossili, microsonda, censura) e sui generatori dei laboratori.
- Spiegazioni estese per tutte le tappe di Iride (2-79), con i valori calcolati in `content/lezioni/M03-valori.R` sui fossili, sulle rocce e sui generatori dei laboratori.
- Spiegazioni estese per tutte le tappe di Aurea (2-81), con i valori calcolati in `content/lezioni/M04-valori.R` sulle distribuzioni del modello e sui generatori dei laboratori.
- Spiegazioni estese per tutte le tappe di Gemina (2-93), con i valori calcolati in `content/lezioni/M06-valori.R` sui fossili, sulle misure appaiate, sulle rocce e sui generatori dei laboratori.
- Spiegazioni estese per tutte le tappe di Annula (2-100), con i valori calcolati in `content/lezioni/M07-valori.R` sui fossili, sul protocollo di validazione e sugli esempi simulati.
- Spiegazioni estese per tutte le tappe di Polychroma (2-108), con i valori calcolati in `content/lezioni/M08-valori.R` sulle rocce, sulle composizioni e sui raggruppamenti.
- Spiegazioni estese per tutte le tappe di Borealis (2-106), con i valori calcolati in `content/lezioni/M09-valori.R` sulla serie della CO₂, sui processi simulati e sui test ADF e KPSS.
- Spiegazioni estese per tutte le tappe di Futura (2-110), con i valori calcolati in `content/lezioni/M10-valori.R` sui riferimenti, sul SARIMA della CO₂, sulla validazione temporale, sul VAR e sui fossili.
- Spiegazioni estese per tutte le tappe di Locus (2-110), con i valori calcolati in `content/lezioni/M11-valori.R` su distanze, CRS, appartenenze, vicinati, indice di Moran, semivarianza, copertura e previsione spaziale.
- Spiegazioni estese per tutte le tappe di Tessera (2-110), con i valori calcolati in `content/lezioni/M12-valori.R` su geometria raster, maschere, aggregazione e allineamento, morfometria, ombreggiatura, indici di bande, sintesi zonali e ricampionamento a blocchi.
- Spiegazioni estese per tutte le tappe di Basalto (2-66), con i valori calcolati in `content/lezioni/T00-valori.R` sul registro dei provini e sugli otto esperimenti A/B; gli esempi Python sono spiegati accanto ai frammenti R corrispondenti.
- Spiegazioni estese per tutte le tappe di Strata (2-63), con i valori calcolati in `content/lezioni/M13-valori.R` sulla cronologia e sul proxy della carota, sui 500 scenari delle ancore e sui sei esperimenti A/B.
- Spiegazioni estese per tutte le tappe di Ignis (2-66), con i valori calcolati in `content/lezioni/M14-valori.R` sui cento massimi annuali, sul modello Gumbel, sui bootstrap, sugli scenari GEV e sui sette esperimenti A/B.
- Spiegazioni estese per tutte le tappe di Argenta (2-58), con i valori calcolati in `content/lezioni/M15-valori.R` sui 24 provini, sulle prove di esportazione, sulle impronte, sul piano di ricampionamento condiviso e sui sei esperimenti A/B.
- Spiegazioni estese per tutte le tappe di Prisma (2-62), con i valori calcolati in `content/lezioni/M16-valori.R` sulla separazione per stazioni, sui classificatori (centroide, vicini, albero, foresta, logistica), sulle metriche e sui sei esperimenti A/B; con Prisma tutte le diciassette lezioni hanno la spiegazione estesa.
- Le slide dell’edizione R6 dei moduli con una lezione non vengono più mostrate: le rotte `#modulo-<ID>/slide/<n>` aprono le tappe della lezione (`#lezione-<ID>`), e nei materiali del modulo il PDF e la lettura del fascicolo puntano alla nuova presentazione. I macroprogetti P01-P11 conservano le proprie slide.
- Rimosso lo strato R6 dei diciassette moduli con una lezione: 653 slide SVG e 366 pannelli, i PDF e i sorgenti LaTeX dei fascicoli, figure, diagrammi TikZ, estratti e risultati delle figure, script `materiali/R/*_figure.R`, mappe e raccordi delle slide, guida e indice del corso R6, rapporto e registro della rilettura, guida dei laboratori M05 con le soluzioni, importatore `scripts/import-course.py` e verifica della consegna R6. `moduli/*/modulo.json` e `content/catalogue.json` conservano titolo, percorso e laboratori; ricerca, pagine testuali e schede dei moduli usano le sezioni e le tappe delle lezioni; l’archivio scaricabile diventa `GeoStatLab_codice_dati.zip`. I laboratori N01-N20, i dati e le funzioni comuni restano in `materiali/`; le spedizioni P01-P11 mantengono i propri fascicoli in attesa delle nuove presentazioni.
- Nuove presentazioni delle spedizioni P01-P11 nello stile delle lezioni planetarie (318 pagine): copertina con scena 3D, indice dei capitoli, caso guida, capitoli della spedizione, tre fasi della missione con gli scenari A e B del primo esperimento di ogni fase, sintesi e riferimenti. Sorgenti in `lezioni/P<NN>_<nome>/` con codice, script delle figure, diagrammi TikZ, esperimenti, dati e provenienza; copertine costruite da `lezioni/Edizione_P01-P11/copertine.py` (Blender Cycles, 2400 × 1500 pixel, materiali procedurali); confronto con statsmodels delle covarianze di P03-P05 in `lezioni/Edizione_P01-P11/verifica_covarianze.py`.
- Le spedizioni sono lezioni a tappe (`#lezione-P01`, …): la pagina della missione rimanda alla presentazione, le briciole di pane portano a Spedizioni e alla missione, l’ultima tappa torna alla missione. Le soluzioni ragionate si eseguono dal progetto R della spedizione, che contiene lo script `R/<id>_figure.R`, i dati e i risultati.
- Rimosso lo strato R6 delle spedizioni e del lettore di slide: 208 slide SVG e 128 pannelli, PDF, sorgenti LaTeX e strumenti di compilazione dei fascicoli, figure, diagrammi, estratti, risultati e registri, script `materiali/R/P*_figure.R` (ora nelle cartelle delle lezioni), lettore `#modulo-<ID>/slide/<n>` e relativo progresso locale, campo `edition`, script di ottimizzazione degli SVG delle slide. I vecchi indirizzi delle slide aprono le tappe; il catalogo dei laboratori e gli esperimenti rimandano alle presentazioni e alle tappe delle lezioni; i caratteri del corso sono in `lezioni/Font/`.
- Slide 3 di Terra, Tellus, Iride, Aurea, Pelago e Gemina ricostruita nei sorgenti LaTeX, che la omettevano; l’importatore la legge dal sorgente e le trascrizioni `fromPdf` di `lezioni/lezioni.json` sono state rimosse. I PDF ricompilati di Iride, Aurea e Pelago coincidono con quelli distribuiti, pagina per pagina, salvo le modifiche testuali di questa revisione. Ricompilati con Nimbus Sans i PDF di T00, M03-M05, M13-M16 e P01-P11 (le spedizioni erano state composte con il carattere di riserva TeX Gyre Heros). Tolti i rimandi residui all’edizione R6 da slide, spiegazioni estese, note dei progetti, catalogo dei laboratori e indici delle slide di M10-M12 (colonna `pagine_sito_R6`); eliminate le copie dei vecchi moduli conservate nelle lezioni (`modulo*_originale.json`, README, narrativa e `planets.js` di M03, M06, M08 e M09, script delle figure di M06 e dei calcoli di M05) e `content/origin.json`. I caratteri del sito sono serviti da `assets/fonts/`, copiati da `lezioni/Font/` durante la compilazione.
- Titoli delle tappe: nell'importatore il segno `\%` non apre più un commento (Aurea, tappa 47, «Il 95% centrale lascia due code uguali») e le formule brevi compaiono in caratteri Unicode (H₀ in Gemina, CO₂ in Borealis, 1/√B in Aurea).
- Pianeti compagni: quaderni di Tellus, Iride, Aurea e Gemina accanto a quello di Pelago (48 schede) e 240 notebook svolti M01-M12, pubblicati in `notebook/` con i file che citano e con la stessa politica di sicurezza delle altre pagine. Le tappe di M10-M12 rimandano ai notebook citati nelle slide; nei notebook i rimandi alle pagine del PDF portano alle tappe.
- Tappe senza immagini della pagina: la copertina è ricomposta come testo del pannello (pianeta, modulo, titolo, sottotitoli, autore, licenza) e le 1165 figure sono portate sul pannello scuro da `scripts/lessons/figure_tone.py` (palette delle presentazioni sui token del sito, testo e tratti chiari, campiture invertite in modo monotono in OKLab, intestazioni di tabella scure con testo chiaro, scale continue e raster intatti). I grafici prodotti eseguendo il codice delle tappe ricevono la stessa trasformazione nel browser; lo scaricamento conserva l’SVG di R. La slide 3 di M01-M04 e M06, prima ritagliata dal PDF, è trascritta con riquadri, codice e diagramma TikZ.
- Nomi dei pianeti M10-M12 allineati alle presentazioni (Futura, Locus, Tessera); nelle briciole di pane il sistema porta il nome della stella; le regioni delle lezioni conservano acronimi e nomi propri.
- Escaping automatico del markup: tutte le viste usano `html```, che restituisce markup sicuro, mantiene il markup annidato e sfugge ogni interpolazione. ESLint vieta di assegnare `innerHTML` con valori diversi da `html```; Prettier non riformatta più il contenuto dei template.
- Spiegazioni estese per concetti: Basalto, Strata, Ignis, Argenta e Prisma riscritte a partire dal problema e dalla sua giustificazione; spiegazioni delle spedizioni P01-P11 (307 tappe) con i valori ricalcolati dai dati e dagli script di ogni spedizione; introduzioni discorsive ai capitoli (`## Capitolo · TITOLO` nei file delle spiegazioni), mostrate nella scheda della regione e nella prima tappa del capitolo; controllo di stile in `tests/lessons.test.mjs`. Nelle spiegazioni di M01-M12 le frasi che descrivevano la slide, i riquadri e le note sono riscritte come enunciati sul contenuto.
- Niente valutazioni rivolte agli studenti: i quaderni di Tellus, Iride, Aurea, Pelago e Gemina non hanno più domande né controllo degli indicatori con le spunte di verifica, e le istruzioni generali non chiedono più di scrivere una previsione (PDF, script R e schede del sito rigenerati); la scheda propone la tabella del confronto e gli appunti. Il taccuino delle esplorazioni conserva le annotazioni senza completamento per autovalutazione. Le slide di verifica diventano slide di contenuto: Aurea 81 «Quattro situazioni e i loro controlli», Pelago 108 «Sei nodi del ragionamento», Gemina 93 «Esercizio conclusivo · due contrasti pianificati» (sorgenti, PDF, figure e tappe).

## 4.2.0 – ambiente cosmico tridimensionale (15 novembre 2026)

- Galassia WebGL da 1.200.000 stelle, con worker, buffer trasferibili e cache fra le visite.
- Nucleo volumetrico, bracci, disco diffuso, alone e 18.000 particelle di gas galattico.
- Eliminato il fondale Canvas 2D: nebulose a densità 3D con emissione/assorbimento, 52.000 punti ambientali, fascia galattica e galassie lontane.
- Ambiente condiviso con la camera orbitale e mantenuto nel passaggio al dossier planetario.
- Risoluzione adattiva delle nebulose e ripristino del contesto WebGL nei sistemi.
- Shader e dati procedurali locali, senza nuove immagini o dipendenze runtime.
- Dettagli e collaudo: [docs/REVISIONE_4_2_0.md](docs/REVISIONE_4_2_0.md).

## 4.1.0: impianto grafico, briefing e audio di bordo

- Scala tipografica di sette gradini in rem (minimo 12 px) al posto di 31 dimensioni in pixel; 199 colori del testo ridotti a otto toni, con ruoli e superfici nominati e un test di contrasto WCAG AA.
- Intestazione da 190 a 102 px sui telefoni e da 151 a 105 px sui desktop; navigazione che scorre lateralmente; pulsante del movimento a icona.
- Home con la mappa galattica nella prima schermata e il testo introduttivo nel «Dossier della spedizione»; barra del sistema selezionato sugli schermi stretti; nessuno spostamento del layout.
- Catalogo degli esperimenti raggruppato per modulo (sul telefono da 34.646 a 2.728 px), barra degli strumenti visibile durante lo scorrimento, vista a elenco.
- Testo corrente limitato a 60ch, da 58 a 75 caratteri per riga.
- Briefing di cinque schede alla prima visita della home, con riquadro sull’elemento reale, tastiera, Esc e ritorno del focus; suggerimenti di una riga alla prima visita di sistemi, moduli e laboratori.
- Audio sintetizzato con la Web Audio API, spento per impostazione predefinita, caricato solo dopo il consenso; CSP invariata.
- Galassia con renderer CPU disegnata su richiesta, con campo stellare memorizzato: nessun task lungo a regime nella home.
- Dettagli, misure e scelte in [docs/REVISIONE_4_1_0.md](docs/REVISIONE_4_1_0.md).

## 4.0.0: revisione della qualità del codice e del sito

- Nessuno scorrimento laterale a 320 px; lo spostamento del layout al primo caricamento scende da 0,70–0,98 a non oltre 0,002.
- Con grafica software (SwiftShader, llvmpipe) o con fotogrammi lenti, pianeti e vista di sistema passano al renderer canvas; il thread principale resta libero.
- Campi estesi degli esperimenti e soluzioni ragionate caricati soltanto nelle viste che li usano: la parte comune della pagina scende da 1,11 MB a 0,63 MB, e da 314 a 188 KB compressi.
- Nessuna violazione axe-core sulle 254 rotte raggiungibili, a 390 e a 1440 px; codice e formule scorrevoli raggiungibili da tastiera; avviso quando il browser non conserva gli appunti.
- Escaping centralizzato in `src/html.js`, Trusted Types obbligatori nella CSP, verifica delle versioni dei pacchetti R rispetto al lock.
- Sorgenti formattati con Prettier; ESLint, Stylelint e Prettier in `npm test` con soglia di complessità non crescente; controllo dell’ordine delle dipendenze fra script; copertura misurabile; scomposte le cinque funzioni più complesse con verifica di equivalenza.
- CSS ripulito: 104 dichiarazioni inattive rimosse, una sola definizione della tavolozza, breakpoint da 14 a 11.
- Metadati Open Graph con immagine di anteprima, titoli dei laboratori e 29 pagine testuali senza script in `percorso/`; conteggi della pagina derivati dai dati.
- Dal controllo finale del pacchetto: la verifica dei pacchetti R interroga soltanto i pacchetti del lock e non scarica più 3,4 MB inutilizzati; il controllo dei fotogrammi lenti usa la mediana degli ultimi otto intervalli e interviene anche sulla pagina di modulo; l’anteprima verificata di un laboratorio resta leggibile mentre R la ricalcola.
- Dettagli e motivazioni in [docs/REVISIONE_4_0_0.md](docs/REVISIONE_4_0_0.md).

## 3.9.1 — Coerenza dei percorsi, delle soluzioni e dei risultati

- Rimosso il secondo navigatore per passi e il download duplicato nei terminali dei progetti; lettura autonoma degli esperimenti preservata.
- Configurazione stellare conservata nei collegamenti e nel ritorno dall’esplorazione, anche dopo ricaricamento.
- Interruzione efficace anche durante il caricamento del campione, con possibilità di ripetere il calcolo.
- Ordinamento dei sistemi di esopianeti indipendente dalla lingua del sistema operativo; anteprime, soluzioni e programmi riallineati.
- Controllo dei byte e dei membri dei cinque pacchetti osservativi, delle guide derivate e dei programmi scaricabili.
- Documentazione corrente riallineata alle funzioni disponibili; corretta la distinzione fra cinque missioni, sei temi astronomici e tredici famiglie. I 68 mondi condividono ancora cinque progetti.

## 3.9.0 — Soluzioni ragionate e terminali dei progetti

- Cinque mini-progetti con 23 passaggi spiegati ed eseguibili, suggerimenti progressivi, interpretazioni specifiche e programmi completi.
- Undici spedizioni del corso con 44 passaggi e script R formattati, equivalenti agli originali e scaricabili per RStudio; requisiti locali espliciti.
- Varianti modificabili ed esportabili, separate dall’interpretazione di riferimento. Tabelle dei risultati intermedi e stato dei risultati aggiornato dopo modifiche dei parametri.
- Guide testuali nei pacchetti delle cinque missioni. Nessun cambiamento ai dati, alle presentazioni o ai 139 esperimenti esistenti.

## 3.8.0 — Ambienti planetari e missioni su dati reali

- Tredici famiglie visive originali, livelli L1–L5 e texture 2K/4K.
- Cinque progetti osservativi con campioni ufficiali congelati, provenienza, formule, codice R commentato e pacchetti autonomi.
- Associazione coerente dei mondi complementari a missioni condivise dello stesso livello; identità dei pianeti del corso conservata.
- Verifica SHA-256 dei campioni, stato esplicito dei risultati dopo modifiche e annullamento del calcolo.
- 143 scenari R nativi; test aggiuntivi su famiglie, missioni, archivi e integrità dei dati.
- Compattazione dei soli SVG generati durante la build: 17,6 MB risparmiati, con confronto pixel per pixel identico per tutte le 1.123 slide e figure pubblicate. Sorgenti originali conservati.

## 3.7.0 — Percorso del corso ed esplorazioni complementari

- Distinzione visiva dei 17 mondi del corso e delle 68 destinazioni complementari mediante colore, anelli, simboli ed etichette testuali.
- Livello indipendente dall’appartenenza, preparazione consigliata e collegamenti diretti al modulo.
- Sei letture scientifiche riutilizzate per tipologia di mondo, con domande, confronto dei parametri sintetici, formule, fonti NASA/USGS ed esportazione CSV.
- Taccuino separato delle esplorazioni: salvataggio esplicito, conclusione per autovalutazione ed esportazione JSON, senza modificare il progresso del corso.
- Anteprime al puntamento e da tastiera, pulsanti di accesso e impaginazione adattiva. Nessuna nuova dipendenza.

## 3.6.0 — Paesaggio cosmico e terminale R

- Sfondo procedurale condiviso: nebulose, polveri, stelle con parallasse e galassie lontane; generazione della texture in un worker locale.
- Un solo comando di pausa per sfondo, pianeti e mappa, con rispetto del movimento ridotto e sospensione in background.
- Sorgente visibile in tutti i 139 esperimenti, commenti per istruzione, numeri di riga, parametri sincronizzati e lettura per passi.
- Download degli script completi con commenti, preservando le istruzioni R; spiegazioni del modello sospese per codice modificato.
- Caratteri originali del corso conservati; disposizione affiancata su desktop ampi e sequenziale su mobile.

## 3.5.0 — Narrazione scientifica e ricognizione di Pelago

La pagina iniziale introduce il motivo della spedizione e i 17 sistemi collegano la propria destinazione a una domanda scientifica. Il modulo M05 comprende nove sequenze narrative originali, articolate in tre fasi, con previsione prima del calcolo, interpretazioni riferite alle metriche R e raccordi fra attività. Le altre 130 attività conservano i testi didattici precedenti.

Il taccuino di Pelago registra soltanto configurazioni eseguite e salvate esplicitamente dall’utente, con parametri, osservazioni e due eventuali scenari. Le registrazioni rimangono nel browser e sono esportabili. Cambiamenti di parametri o codice invalidano il commento corrente; il codice personalizzato sospende l’interpretazione automatica del modello originale.

## 3.4.0 — Sistemi stellari e superfici planetarie

- Navigazione unificata: punti nella galassia, zoom nel sistema, esplorazione dei cinque pianeti e ingresso nel modulo.
- 17 sistemi sintetici e 85 pianeti, con stelle F/G/K/M estratte mediante seme riproducibile e nuova configurazione nella sessione.
- Parametri coerenti di luminosità, periodo e bilancio radiativo, formule esplicite, scale dichiarate e fonti scientifiche.
- Superfici procedurali rigenerate a 2048 × 1024; nuovi dettagli, campionamento bilineare e luce proveniente dalla stella nei sistemi.
- Eliminata la seconda mappa a schede: home e voce Mappa stellare condividono il navigatore.
- Verifiche dei modelli fisici, dei collegamenti dei 17 sistemi e delle 85 schede; shader compilati con EGL.

## 3.3.1 · 13 novembre 2026

- Ampliata la carta stellare e aumentata la popolazione da 24.000 a 120.000 stelle sul desktop; il modello per schermi stretti ne comprende 60.000. Aggiunte distribuzioni interbraccio, polveri più estese e maggiore varietà luminosa.
- Sostituite le etichette sovrapposte ai pianeti con richiami a segmenti e due colonne distanziate. Ogni destinazione riporta nome, codice e argomento; selezione e puntamento sono evidenziati in ambra.
- Ridisegnati cornice, controlli e scheda del modulo, con ritratto planetario e testi più grandi. La camera riserva spazio ai richiami e mantiene la rotazione dei mondi.
- Ottimizzata la proiezione software e limitato il suo aggiornamento a circa 30 fotogrammi al secondo. Verificati determinismo delle particelle, separazione delle etichette e navigazione.
- Riallineato il metadato di `symbol-tree` alla versione 3.2.4 del tarball già bloccato; aggiunto il controllo di coerenza fra versione e URL di ogni dipendenza npm.

## 3.3.0 · 13 novembre 2026

- Sostituita l’immagine della galassia con un modello tridimensionale: quattro bracci di particelle, nucleo volumetrico, pianeti sferici e anelli, con rotazioni indipendenti.
- Aggiunti camera prospettica, trascinamento, zoom, comandi da tastiera, ripristino della vista e avvicinamento al pianeta prima dell’apertura del modulo.
- Conservate le schede dei 17 moduli; aggiunto il menu delle destinazioni per raggiungere ogni pianeta anche in una vista affollata. La scena si adatta agli schermi stretti e rispetta la pausa e la preferenza per il movimento ridotto.
- Alternativa Canvas con le stesse coordinate spaziali, campionamento che conserva tutti i bracci e aggiornamento delle texture in pausa. Risorse e animazioni della galassia vengono liberate uscendo dalla home.
- Rimossi immagine e generatore della galassia precedente. Nessuna nuova dipendenza npm o CDN; asset locali, CSP e SRI rimangono in uso.
- Verificati modello e proiezione, navigazione, formule e controlli di sicurezza. Compilati e collegati i sei shader in OpenGL ES. Il browser disponibile ha consentito il collaudo della modalità Canvas; la resa WebGL nel browser non è stata verificata in questo ambiente.

## 3.2.4 · 10 novembre 2026

- Rigenerato `package-lock.json` dal registro pubblico npm mantenendo `jsdom@26.1.0`. Corretti la versione inesistente `@asamuzakjp/css-color@3.2.1` e il vincolo errato di `cssstyle@4.6.0`; la dipendenza risolta è `@asamuzakjp/css-color@3.2.0`.
- Installazione CI con cache dedicata al runner e registro esplicito; aggiunta la verifica dell'albero installato mediante `npm ls --all`. Restano attivi il blocco degli script di installazione e l'audit delle vulnerabilità.
- Aggiornate le istruzioni per l'errore E404. Le slide R6 e i programmi degli esperimenti conservano i contenuti della consegna precedente.
- Collaudo locale: riprodotto il 404 della 3.2.3; `npm ci` riuscito in una directory isolata con cache vuota, albero delle dipendenze valido e audit npm senza vulnerabilità note. Superati 24 test e i controlli DOM su 28 moduli e 1.730 espressioni. Verifica eseguita con Node 24.22.1 e npm 11.9.0; il workflow GitHub resta configurato per Node 22 e la suite Chromium sarà eseguita sul runner.

## 3.2.3 · 10 novembre 2026

- Rimosso il collegamento «Revisione delle slide» dal piè di pagina e i richiami al rapporto dal catalogo, dalla pagina Materiali e dall'indice HTML dei PDF.
- Rimosse le note di lavorazione dal lettore delle slide e i relativi metadati dai dati pubblicati.
- Rapporti, registri editoriali e file di lavorazione esclusi dalla distribuzione web e dal download didattico; originali conservati nei sorgenti del progetto.
- I manifesti pubblici descrivono ora soltanto i file realmente distribuiti. Un controllo della build impedisce di reintrodurre documenti o collegamenti editoriali nell'interfaccia.


## 3.2.2 · 10 novembre 2026

- Corrette le associazioni fra spedizioni e moduli preparatori, ora derivate dalle attività effettive.
- Eliminati 136 selettori obsoleti e l'alias della vecchia home; consolidate regole del pannello galattico e dimensioni responsive dei laboratori.
- Coordinate della galassia legate agli identificativi; settori e conteggi derivati dai cataloghi; etichette leggibili sul nucleo luminoso.
- Rigenerazione unica dei due ZIP scaricabili e del CSV; rimossi tre log di compilazione dal download R6. Il controllo rileva anche membri mancanti, aggiunti, duplicati e alterati.
- Aggiornati architettura e rimandi ai rapporti, distinguendo verifiche correnti e storiche.
- Collaudo: 23 test, 1.730 espressioni matematiche, 1.095 membri degli archivi e 28 percorsi controllati in Chromium a 1.363 e 340 pixel CSS senza overflow. Dettagli e limiti in [REVISIONE_3_2_2.md](docs/REVISIONE_3_2_2.md).


## 3.2.1 — 10 novembre 2026

- Attribuzione a Marzio De Corato nella barra introduttiva, nel piè di pagina e nei metadati della pagina.
- Collegamento a Topological Manifolds, il sito principale di cui GeoStat Lab è un modulo didattico, disponibile da ogni percorso.
- Autore, nome e indirizzo del sito principale centralizzati nella configurazione e inseriti nella pagina durante la build; rimosso il precedente inserimento del link tramite JavaScript.


## 3.2.0 — 10 novembre 2026

- Home trasformata in una galassia con 17 pianeti rotanti, cinque regioni e rotte illustrative.
- Selezione mediante puntatore, tocco e tastiera; scheda persistente e pulsante Viaggia collegati al catalogo del corso.
- Transizione avviata anche verso la Terra dalla home; selezioni accidentali durante gli spostamenti del mouse filtrate.
- Disposizione mobile in tre colonne, ritorno alla mappa e controlli di navigazione nel DOM virtuale e nella pipeline Chromium.
- Nessuna modifica ai metodi statistici, ai programmi R o ai materiali R6.

Validazione: `npm test` e `npm run test:dom`; controlli interattivi in Chromium sulle larghezze CSS 340, 681 e 1363. La suite completa Python/Playwright resta affidata alla pipeline GitHub e non è stata eseguita localmente per questa modifica della home.


## 3.1.2 — Correzione dell’ingombro dei pianeti

- Contenuto l’overflow dei riferimenti geometrici della Terra e dei pianeti nelle intestazioni, mediante un contenitore riservato alla decorazione. Testi e comandi restano esterni al ritaglio.
- Conservati geometria, dimensioni e motore WebGL delle rotazioni.
- Esteso il test Chromium a home, 28 moduli e lettura con formule a 320, 390, 430, 768 e 1440 px; invariata l’asserzione rigorosa sulla larghezza.
- Aggiunto `qa/browser/layout.json` agli artefatti diagnostici, con URL, larghezze ed elementi candidati in caso di errore.

## 3.1.1 — Consolidamento editoriale e del collaudo

- Corretto il confronto delle metriche: struttura, denominazioni, tipi, valori testuali e tolleranze numeriche; ogni discrepanza fa fallire l’attività.
- Riscritti i limiti generici di 121 esperimenti dopo confronto con i rispettivi algoritmi, conservando i 18 già specifici.
- Allineate le 28 schede dei moduli al percorso interattivo mediante generazione riproducibile.
- Unificate istruzioni di pubblicazione e preparazione del collaudo browser; rimossa l’anteprima iframe incompatibile con la CSP.
- Eliminate le pagine obsolete non richiamate dal routing; introdotto il controllo delle copie generate e degli archivi.
- Separati rapporti storici e prove della revisione corrente. Codici R, parametri e materiali R6 conservati.


## 3.1.0 — 10 novembre 2026

### Sicurezza applicativa

- Validazione rigorosa dei parametri, dei JSON importati e dei risultati R, con limiti di dimensione e rifiuto di chiavi pericolose.
- Blocco dell’esecuzione automatica di codice importato o modificato prima del comando esplicito nell’editor.
- Eliminazione delle richieste di calcolo obsolete, scadenza di avvio e calcolo, ripristino del runtime dopo codice personalizzato.
- Validazione degli SVG prima di mostrarli e scaricarli; neutralizzazione delle formule nei CSV.
- CSP della pagina rafforzata, integrità SRI per script e stili, restrizione delle estensioni TeX di MathJax.
- Server locale con controlli su metodi, Host, percorsi, file nascosti e collegamenti simbolici.

### Distribuzione e manutenzione

- Lockfile npm e requisiti Python con versioni e hash; Playwright aggiornato a 1.65.0 mantenendo Ubuntu 24.04 e Python 3.12.
- Verifica SHA-256 di 249 file vendorizzati e delle impronte ufficiali disponibili per webR e pacchetti R.
- Azioni GitHub dirette fissate a commit; Dependabot, CodeQL, audit npm e test di regressione della sicurezza.
- Generazione di header per hosting compatibili e documentazione dei limiti di GitHub Pages.
- README completo, politiche di sicurezza e contribuzione, guida operativa e archivio sorgente per GitHub.

### Conservazione dei contenuti

Restano disponibili i 139 esperimenti, le 11 spedizioni e tutti i materiali originali R6. Template, font, formule e codice scientifico non ricevono modifiche intenzionali in questa revisione. I controlli verificano la conservazione byte per byte della consegna originale.
