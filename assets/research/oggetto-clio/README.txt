La legge di attività della cometa Clio
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire oggetto-clio.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Con che rapidità la cometa si illumina avvicinandosi alla stella, e che cosa accade alla stima se si includono le osservazioni oltre la distanza di attivazione?

Orbite della cometa e dell’osservatore complanari; nelle stime reali contano anche l’apertura dello strumento e il metodo di osservazione.

L’attività del modello è simmetrica rispetto al perielio e si accende bruscamente a 3 UA; le comete reali mostrano spesso asimmetrie e transizioni graduali.

Una sola legge di potenza per tutto il passaggio è un’approssimazione: n può cambiare lungo l’orbita.

L’oggetto dell’atlante è immaginario; le osservazioni sono generate da scripts/objects/casi-studio.mjs con lo stesso modello fisico che disegna la scena.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
