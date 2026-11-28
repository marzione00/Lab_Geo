Terremoti e sollevamento del suolo nella caldera di Tiche c
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M20-c.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Il settore periferico della caldera di Tiche c è davvero meno sismico di quello centrale, una volta considerata la diversa velocità di sollevamento del suolo?

Campione sintetico: nelle sequenze reali i giorni consecutivi sono correlati e gli sciami durano spesso più di un giorno.

Il modello di quasi-Poisson corregge gli errori standard e lascia invariate le stime; la sua varianza proporzionale alla media è un’ipotesi, e un modello binomiale negativo, con varianza che cresce con il quadrato della media, pesa in modo diverso conteggi piccoli e grandi.

Gli intervalli di Wald sono approssimati e peggiorano con pochi eventi; gli intervalli di verosimiglianza profilo, calcolati in R da confint, sono più affidabili.

Le unità sono trattate come indipendenti: conteggi vicini nello spazio o nel tempo possono essere correlati, e la correlazione si aggiunge alla sovradispersione.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
