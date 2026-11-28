Metalli sotto il limite di rivelabilità nelle acque acide di Proteo f
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M17-f.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quanto è più povera di zinco e rame, rispetto a calcio e magnesio, l’acqua del lago di miniera di Proteo f rispetto al drenaggio della galleria, e quanto dipende la risposta dai valori sotto il limite di rivelabilità?

Campione sintetico: la concentrazione totale varia in modo lognormale e i campioni sono indipendenti, mentre le acque reali seguono le piene e le stagioni.

La sostituzione con una frazione fissa del limite tratta allo stesso modo tutti i valori sotto il limite; i metodi basati su modelli dei log-rapporti stimano un valore diverso per ogni campione.

Il confronto dei bilanci usa il test t di Welch, che presuppone bilanci approssimativamente normali in ciascun gruppo.

Le correlazioni fra proporzioni sono calcolate entro un solo gruppo, perché mescolando gruppi diversi la distanza fra i loro centri domina le correlazioni.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
