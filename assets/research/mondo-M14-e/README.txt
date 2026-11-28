La magnitudo con tempo di ritorno di 500 anni nella regione sismica di Pyra e
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M14-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quale magnitudo massima annuale viene superata in media una volta ogni 500 anni nella regione sismica di Pyra e, e quanto dipende la stima dall’ipotesi sulla coda della distribuzione?

Campione sintetico: la serie è completa dal 1950, mentre i cataloghi reali hanno soglie di completezza variabili nel tempo e magnitudo calcolate con scale diverse.

Il modello tratta i massimi annuali come indipendenti e identicamente distribuiti: una tendenza o un cambiamento della strumentazione rende il livello di ritorno una quantità variabile nel tempo.

Il bootstrap parametrico simula dalla distribuzione stimata e ignora l’incertezza sulla scelta del modello; se la forma stimata è lontana da quella vera, l’intervallo può escludere il livello vero.

Un solo valore per anno scarta gli altri eventi intensi dello stesso anno, che i modelli a soglia usano.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
