Il carico di neve di progetto per la base artica di Pyra d
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M14-d.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quale carico di neve al suolo con tempo di ritorno di 50 anni va adottato per gli edifici della base artica di Pyra d, e quanto cambia la stima con una serie di 15 inverni?

Campione sintetico: la serie è stazionaria, mentre il riscaldamento climatico può modificare nel tempo la distribuzione dei carichi; per il carico sul tetto servono anche i coefficienti di forma della copertura.

Il modello tratta i massimi annuali come indipendenti e identicamente distribuiti: una tendenza o un cambiamento della strumentazione rende il livello di ritorno una quantità variabile nel tempo.

Il bootstrap parametrico simula dalla distribuzione stimata e ignora l’incertezza sulla scelta del modello; se la forma stimata è lontana da quella vera, l’intervallo può escludere il livello vero.

Un solo valore per anno scarta gli altri eventi intensi dello stesso anno, che i modelli a soglia usano.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
