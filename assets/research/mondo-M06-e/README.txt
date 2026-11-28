Spessore del ghiaccio marino di Dione e: trivella e induzione elettromagnetica
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M06-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Lo strumento a induzione elettromagnetica sottostima lo spessore del ghiaccio di Dione e rispetto ai fori di trivella, e di quanto?

Dati sintetici: errore di misura costante per la trivella e per la sonda; nelle misure reali neve e acqua interstiziale alterano la lettura della sonda.

La potenza è stimata ricampionando tutte le misure disponibili: descrive esperimenti con effetti e dispersioni simili a quelli già misurati.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
