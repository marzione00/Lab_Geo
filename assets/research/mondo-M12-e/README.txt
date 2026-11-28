Tessera e pianure di Aeria e: pendenze e risoluzione del modello del terreno
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M12-e.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: La differenza di pendenza fra la tessera e le pianure di Aeria e resta visibile quando il modello del terreno ha celle di 800 m o di 1,6 km?

Modello sintetico: la tessera è un disco isotropo, mentre le tessere reali hanno creste e solchi orientati secondo le direzioni della deformazione.

Le grandezze derivate dipendono dalla risoluzione: valori calcolati con passi diversi descrivono la superficie a scale diverse.

Il bootstrap a blocchi presuppone che celle di blocchi diversi siano circa indipendenti; blocchi più piccoli della scala della dipendenza producono intervalli troppo stretti.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
