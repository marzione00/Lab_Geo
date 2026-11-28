Le lacune di Kirkwood in un catalogo di semiassi
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire oggetto-lapis.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Le lacune alle risonanze con il gigante dipendono dalla scelta delle classi dell’istogramma, o sono un deficit di asteroidi che un conteggio può misurare?

Catalogo sintetico: profondità e larghezza delle lacune sono quelle del modello della scena, scelte per essere visibili.

Il numero atteso dalle bande laterali presuppone una densità circa lineare attorno alla risonanza; alla risonanza 2:1, vicina al bordo esterno della fascia, la banda esterna lo sottostima.

La probabilità di Poisson tratta il numero atteso come noto e ignora l’incertezza del conteggio nelle bande laterali.

L’oggetto dell’atlante è immaginario; le osservazioni sono generate da scripts/objects/casi-studio.mjs con lo stesso modello fisico che disegna la scena.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
