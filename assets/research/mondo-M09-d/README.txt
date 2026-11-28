Il sollevamento dell’altopiano di Nivalis d misurato da una stazione GNSS
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M09-d.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Di quanti millimetri all’anno si solleva l’altopiano di Nivalis d, e con quale incertezza, se a metà della serie la stazione ha cambiato antenna?

Serie sintetica: il rumore delle serie GNSS reali è descritto meglio da una combinazione di rumore bianco e rumore flicker, la cui memoria decade più lentamente di quella di un processo AR(1).

La correzione basata sul solo ritardo 1 presuppone residui AR(1); con una memoria più lunga la numerosità efficace va stimata dall’intera funzione di autocorrelazione o da un modello dei residui.

Un evento entra nel modello quando una fonte indipendente lo documenta; cercarlo nei dati e stimarlo poi con gli stessi dati rende ottimistica l’incertezza.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
