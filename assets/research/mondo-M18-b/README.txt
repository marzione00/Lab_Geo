Venti alternati nelle bande di nubi di Zefiro b
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M18-b.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Le nubi di due bande adiacenti di Zefiro b si muovono in direzioni casuali, come suggerisce l’insieme delle misure, oppure seguono correnti opposte?

Campione sintetico: le velocità reali delle nubi variano con la latitudine entro ciascuna banda, mentre qui conta soltanto la direzione.

Il test di Rayleigh confronta l’uniformità con un’unica direzione preferenziale: con due direzioni opposte la lunghezza del risultante resta piccola anche se le misure sono concentrate.

Gli intervalli bootstrap presuppongono misure indipendenti, mentre misure dello stesso affioramento o della stessa struttura sono spesso correlate.

La concentrazione di von Mises è stimata con un’approssimazione a partire dalla lunghezza media del risultante, distorta verso l’alto nei campioni piccoli.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
