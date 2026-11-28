# Registro grezzo: una riga per stazione e data, con l'unità dichiarata da ciascuna registrazione.
grezzo <- observations
grezzo$data <- as.Date(grezzo$data)
codice_mancante <- -999
stopifnot(all(c("stazione", "data", "valore", "unita") %in% names(grezzo)))
ripetute <- sum(duplicated(grezzo[, c("stazione", "data")]))
mancanti <- sum(grezzo$valore == codice_mancante)
altre_unita <- sum(grezzo$unita != "°C")

# Funzioni di pulizia e di sintesi: ciascuna scelta del controllo attiva o disattiva un passaggio.
conversioni <- list("°C" = function(v) v, "K" = function(v) v - 273.15)
pulisci <- function(d, sentinella, unita, duplicati) {
  if (sentinella == "escluso") d$valore[d$valore == codice_mancante] <- NA
  if (unita == "convertite") d$valore <- mapply(function(v, u) conversioni[[u]](v), d$valore, d$unita)
  if (duplicati == "rimosse") d <- d[!duplicated(d[, c("stazione", "data")]), ]
  d
}
riassumi <- function(d) {
  s <- split(d$valore, d$stazione)
  data.frame(stazione = names(s), misure = sapply(s, function(v) sum(!is.na(v))),
             media = sapply(s, mean, na.rm = TRUE), mediana = sapply(s, median, na.rm = TRUE),
             massimo = sapply(s, max, na.rm = TRUE), row.names = NULL)
}

# Registro con le scelte correnti e registro con tutti i passaggi di pulizia, per confrontare le medie.
pulito <- pulisci(grezzo, p$sentinella, p$unita, p$duplicate)
sintesi <- riassumi(pulito)
completo <- riassumi(pulisci(grezzo, "escluso", "convertite", "rimosse"))
scarto <- max(abs(sintesi$media - completo$media))
alta <- which.max(sintesi$media)
metrics <- metric(
  "Righe nel registro" = nrow(grezzo),
  "Righe ripetute" = ripetute,
  "Codici di dato mancante" = mancanti,
  "Registrazioni in altre unità" = altre_unita,
  "Righe analizzate" = nrow(pulito),
  "Media complessiva [°C]" = f(mean(pulito$valore, na.rm = TRUE), 4),
  "Stazione con la media più alta" = sintesi$stazione[alta],
  "Media più alta [°C]" = f(sintesi$media[alta], 4),
  "Scarto massimo dalle medie con pulizia completa [°C]" = f(scarto, 3)
)
data <- sintesi
data[, 3:5] <- round(data[, 3:5], 3)

# Serie delle stazioni dopo le scelte correnti e confronto delle medie con la pulizia completa.
g1 <- ggplot(pulito[!is.na(pulito$valore), ], aes(x = data, y = valore)) +
  geom_line(colour = col_geo[1], linewidth = 0.5) + facet_wrap(~stazione, scales = "free_y") +
  scale_x_date(breaks = scales::breaks_pretty(3), labels = scales::label_date_short()) +
  theme(axis.text = element_text(size = 10)) +
  labs(title = "Temperature giornaliere delle fumarole", subtitle = paste("Codice mancante:", p$sentinella, "· unità:", p$unita, "· righe ripetute:", p$duplicate),
       x = NULL, y = "Temperatura [°C]")
confronto <- rbind(data.frame(stazione = sintesi$stazione, media = sintesi$media, versione = "Scelte correnti"),
                   data.frame(stazione = completo$stazione, media = completo$media, versione = "Pulizia completa"))
g2 <- ggplot(confronto, aes(x = stazione, y = media, fill = versione)) +
  geom_col(position = position_dodge(width = 0.75), width = 0.7) +
  scale_fill_manual(values = c("Scelte correnti" = col_geo[2], "Pulizia completa" = col_geo[1])) +
  labs(title = "Media per stazione", subtitle = "Scelte correnti e registro con tutti i passaggi di pulizia",
       x = NULL, y = "Media [°C]")
plots <- list(g1, g2)
