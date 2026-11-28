La massa di Erebo da un’orbita stellare
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire oggetto-erebo.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quanto è precisa la massa di Erebo ricavata dall’orbita di una stella vicina, e quanto pesa l’incertezza sulla distanza?

Orbita kepleriana: mancano la precessione relativistica del pericentro e il moto proprio del buco nero.

La distanza è fissata; nelle analisi reali si stima insieme all’orbita usando anche le velocità radiali.

Gli errori dei parametri vengono dalla curvatura della funzione obiettivo nel minimo, un’approssimazione locale.

L’oggetto dell’atlante è immaginario; le osservazioni sono generate da scripts/objects/casi-studio.mjs con lo stesso modello fisico che disegna la scena.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
