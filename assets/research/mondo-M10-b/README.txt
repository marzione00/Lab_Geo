Prevedere il biossido di zolfo sopra le nubi di Cobalto b
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M10-b.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: Come continuerà il calo del biossido di zolfo sopra le nubi di Cobalto b nei due anni successivi, e quale scala evita previsioni prive di senso fisico?

Serie sintetica: il calo è regolare per tutto il periodo, mentre una nuova iniezione interromperebbe la tendenza senza preavviso nei dati.

Una sola origine di previsione fornisce un solo campione di errori: per confrontare i metodi con più sicurezza la verifica va ripetuta da più origini, con una finestra crescente.

Le bande dei metodi semplici presuppongono errori normali con varianza stimata sui dati di stima; con i logaritmi la previsione riportata è la mediana, e la media risulta più alta.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
