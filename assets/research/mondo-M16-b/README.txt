I campi di noduli polimetallici della piana abissale di Talos b
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M16-b.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Con quale affidabilità si prevede la presenza di noduli in aree non campionate del fondale di Talos b, e quale modello va scelto?

Campione sintetico: la presenza di noduli è binaria, mentre i rilievi reali misurano anche l’abbondanza in chilogrammi per metro quadrato.

I blocchi sono quadrati fissi: se la dipendenza spaziale dei dati si estende oltre il lato di un blocco, una parte di essa collega ancora siti di stima e di verifica.

La validazione incrociata valuta il modello entro l’area campionata; la trasferibilità a regioni con condizioni diverse richiede dati indipendenti.

Le probabilità dei k vicini e degli alberi sono frazioni di pochi siti e possono risultare mal calibrate.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
