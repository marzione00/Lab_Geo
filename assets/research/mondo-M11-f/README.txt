Spessore della neve su un lastrone di ghiaccio marino di Siro f
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M11-f.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quanta parte della variabilità dello spessore della neve su un lastrone di Siro f si può prevedere dai punti vicini, e quale esponente di IDW dà l’errore minore?

Campione sintetico: la dipendenza è isotropa, mentre le dune di neve reali sono allungate nella direzione del vento e producono semivariogrammi diversi lungo e attraverso il vento.

IDW ignora il semivariogramma e manca di un intervallo di previsione; il kriging ordinario sceglie i pesi dal modello di dipendenza e stima la varianza di previsione.

Il semivariogramma calcolato su tutte le coppie presuppone la stessa dipendenza in ogni direzione; una dipendenza anisotropa richiede semivariogrammi direzionali.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
