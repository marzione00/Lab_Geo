Crescita irregolare di una stalagmite della foresta di Chronos e
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M13-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Campioni prelevati ogni millimetro lungo una stalagmite di Chronos e corrispondono a intervalli di tempo uguali, e quanto è durata la fase umida registrata dal δ18O?

Campione sintetico: la crescita cambia bruscamente ai nodi e prosegue senza interruzioni, mentre le stalagmiti reali possono avere lacune di crescita invisibili a occhio.

Il modello classico tratta come indipendenti le età delle ancore e ignora la regolarità dell’accumulo: le sue bande tendono a sottostimare l’incertezza, come mostrato dalle simulazioni di Blaauw e colleghi.

Le età normali sostituiscono le distribuzioni calibrate delle datazioni al radiocarbonio, spesso asimmetriche e con più massimi.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
