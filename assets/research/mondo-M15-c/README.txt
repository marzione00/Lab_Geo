L’acidità delle piogge di Lumen c dopo la chiusura di una fonderia
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M15-c.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Le piogge di Lumen c sono diventate meno acide dopo la chiusura della fonderia, e quanto dipende la risposta dallo stimatore e dal trattamento degli episodi estremi?

Campione sintetico: i campioni hanno peso uguale, mentre le sintesi della chimica delle precipitazioni usano di solito medie pesate sul volume di pioggia.

Le 36 combinazioni coprono soltanto le scelte elencate: la definizione dei gruppi, la soglia degli anomali e il dominio del contratto restano fissi e la curva non ne mostra l’effetto.

Il bootstrap tratta come indipendenti le righe di ciascun gruppo: conservando le righe ripetute dello stesso campione l’intervallo risulta troppo stretto.

La compatibilità con il valore archiviato indica quali universi lo riproducono numericamente e lascia aperta la scelta dell’universo appropriato, che dipende dalla domanda scientifica.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
