L’età della base di una sequenza di loess di Chronos f
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M13-f.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quanto è antica la base della sequenza di loess di Chronos f, un metro sotto la datazione più profonda, e quanto dipende la risposta dal modello età-profondità?

Campione sintetico: la sezione è continua, mentre le sequenze di loess reali possono contenere erosioni e lacune non visibili sul terreno.

Il modello classico tratta come indipendenti le età delle ancore e ignora la regolarità dell’accumulo: le sue bande tendono a sottostimare l’incertezza, come mostrato dalle simulazioni di Blaauw e colleghi.

Le età normali sostituiscono le distribuzioni calibrate delle datazioni al radiocarbonio, spesso asimmetriche e con più massimi.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
