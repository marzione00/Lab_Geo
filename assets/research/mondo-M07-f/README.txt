Concentrazione dei sedimenti e portata dei fiumi di Cassini f
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M07-f.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quale concentrazione di sedimenti in sospensione è attesa in una piena di 400 m³/s, e di quanto la retta dei logaritmi sottostima la media?

Catalogo sintetico: nessuna isteresi fra la fase crescente e quella calante delle piene, che nei fiumi reali produce concentrazioni diverse a parità di portata.

La distanza di Cook indica quanto una coppia sposta la retta; la sua esclusione richiede una ragione fisica documentata.

L’intervallo di previsione presuppone residui indipendenti, con varianza costante nella scala della regressione.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
