Grandi terremoti registrati dalle torbiditi lungo il margine di Pistis c
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M21-c.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Con quale frequenza un segmento del margine di subduzione di Pistis c produce grandi terremoti, se le sue torbiditi sono molto più frequenti di quelle dei segmenti analoghi?

Campione sintetico: nei registri reali l’attribuzione delle torbiditi ai terremoti richiede correlazioni fra canyon diversi, e gli intervalli fra eventi possono essere irregolari.

Il metodo dei momenti tratta le unità analoghe come scambiabili con l’unità locale: se i processi differiscono, la distribuzione a priori trasferisce un’informazione errata, e la probabilità a priori di un risultato così estremo aiuta a riconoscerlo.

La distribuzione a priori ricavata dalle analoghe ignora l’incertezza sui propri parametri; un modello gerarchico stima insieme la distribuzione fra le unità e il parametro locale.

Il tasso è supposto costante nel tempo e la proporzione uguale per tutte le prove: eventi raggruppati nel tempo o nello spazio allargano la distribuzione predittiva.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
