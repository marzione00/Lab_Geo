La granulometria delle dune lineari di Lyra f
GeoStat Lab · Marzio De Corato

1. Estrarre l’intero archivio in una cartella.
2. Aprire R/RStudio e impostare quella cartella come directory di lavoro.
3. Installare ggplot2 se necessario: install.packages("ggplot2").
4. Consultare SOLUZIONE.txt per indizi, spiegazione dei passaggi e interpretazione.
5. Eseguire mondo-M03-f.R. Le figure PDF e risultati.csv vengono scritti nella cartella.

La copia data.csv è il campione sintetico utilizzato. provenance.json documenta il generatore, i parametri del modello, le unità e i limiti. preview.json riporta l’ambiente R nativo e i parametri iniziali verificati.

Domanda: In quale posizione delle dune di Lyra f la sabbia è più grossolana e meglio classata, e come si confrontano i diametri sulla scala dei sedimentologi?

Campione sintetico: diametri mediani lognormali senza bimodalità; le sabbie eoliche reali possono mescolare popolazioni di granuli fini e grossolani.

Il test di Kruskal-Wallis indica che almeno un gruppo differisce dagli altri; per stabilire quali coppie differiscono servono confronti successivi con una correzione per i test multipli.

Il mondo dell’atlante è immaginario; il campione è generato da scripts/worlds/genera.R con il generatore del modulo ospite e i parametri dello scenario riportati in provenance.json.

Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)
Dati: generati da GeoStat Lab, stessa licenza dei materiali.
