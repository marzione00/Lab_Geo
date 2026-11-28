L’area di un paleoalveo sepolto nella pianura di Aster f
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-T00-f.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Con quale distanza fra i sondaggi si stima l’area della sezione del paleoalveo, e perché Simpson non migliora la stima dei trapezi?

Base del riempimento sintetica, formata da due archi di parabola; le sezioni ricostruite dalla geofisica hanno incertezze di profondità di decine di centimetri.

Il riferimento è calcolato dalle stesse misure: l’errore relativo descrive l’effetto della regola e del passo, mentre l’errore di misura resta incluso anche nel riferimento.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
