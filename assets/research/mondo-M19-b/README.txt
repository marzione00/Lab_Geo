L’età di un deposito fluviale di Eone b con aliquote parzialmente sbiancate
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M19-b.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quando si è deposta la sabbia di un terrazzo fluviale di Eone b, se alcune aliquote non sono state esposte abbastanza alla luce prima della sepoltura?

Campione sintetico: le età delle aliquote derivano qui direttamente da un modello, mentre in laboratorio si misurano dosi equivalenti e si dividono per il tasso di dose.

L’esclusione iterativa è simmetrica e puramente statistica: un processo geologico che sposta le età in una sola direzione richiede un criterio indipendente, come la morfologia dei cristalli o la posizione dei campioni.

Le incertezze analitiche sono trattate come indipendenti; una parte comune a tutte le analisi, come la taratura, va sommata a parte come incertezza sistematica.

La media pesata presuppone una sola età vera; con popolazioni di età diverse il risultato cade fra di esse e può non rappresentarne nessuna.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
