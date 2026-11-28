Taratura di uno spettrometro portatile per il ferro delle rocce di Elio e
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M01-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Di quanto sbaglia lo spettrometro portatile sul ferro delle rocce, e quale correzione rende le misure di terreno confrontabili con quelle di laboratorio?

Dati sintetici: la risposta dello strumento è lineare e uguale per tutte le matrici; nelle rocce reali la correzione dipende anche dalla composizione e dalla superficie del campione.

La convalida esclude uno standard alla volta: con pochi standard l’errore di convalida è a sua volta incerto.

L’incertezza dei campioni presuppone che la loro matrice si comporti come quella degli standard.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
