L’energia solare di una giornata ad Aster c
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-T00-c.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Con quale intervallo di registrazione l’irradianza di una giornata con nubi sparse fornisce l’energia ricevuta con un errore inferiore all’1%?

Giornata sintetica: l’irradianza in cielo sereno è una funzione liscia del tempo e le nubi hanno forma gaussiana; le nubi reali hanno bordi irregolari e durate molto variabili.

Il riferimento è calcolato dalle stesse misure: l’errore relativo descrive l’effetto della regola e del passo, mentre l’errore di misura resta incluso anche nel riferimento.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
