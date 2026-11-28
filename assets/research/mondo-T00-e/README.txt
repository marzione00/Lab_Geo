Il carbonio organico nel suolo di una foresta di Aster e
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-T00-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quanto carbonio organico contiene il primo metro di suolo, e quanto cambia la stima con prelievi ogni 2,5, 5 o 12,5 cm?

Profilo sintetico con un limite dell’orizzonte organico largo circa un centimetro; nei suoli reali pietre e radici rendono la densità di carbonio irregolare anche fra livelli vicini.

Il riferimento è calcolato dalle stesse misure: l’errore relativo descrive l’effetto della regola e del passo, mentre l’errore di misura resta incluso anche nel riferimento.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
