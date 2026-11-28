Morfometria dei bacini idrografici di Ione e
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M08-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Le misure morfometriche dei bacini delle pianure di Ione e distinguono i bacini impostati su argille da quelli impostati su sabbie e ghiaie?

Campione sintetico: clima e ricarica sono uniformi, mentre la densità di drenaggio dei bacini reali dipende anche dalle precipitazioni e dalla vegetazione.

Le componenti principali riassumono correlazioni lineari; relazioni curve fra le variabili richiedono trasformazioni o metodi non lineari.

Gruppi e componenti descrivono il campione analizzato: la loro stabilità va verificata con dati indipendenti o con il ricampionamento.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
