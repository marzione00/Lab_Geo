Periodo ed eclisse nella curva di luce di Diade
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire oggetto-diade.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Quale periodo orbitale si ricava da quattro notti di fotometria con lacune e fluttuazioni, e quanto dipende dal modello usato per il periodogramma?

La curva di luce del modello approssima la nana rossa con una sfera e trascura la sua luce: l’eclisse risulta quasi totale.

Le lacune fra le notti producono periodi alias, massimi secondari a frequenze che differiscono di un ciclo al giorno.

La durata dell’eclisse è misurata su classi di fase di 0,02, circa 4 minuti; un valore più preciso richiede un modello della forma dell’eclisse.

L’oggetto dell’atlante è immaginario; le osservazioni sono generate da scripts/objects/casi-studio.mjs con lo stesso modello fisico che disegna la scena.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
