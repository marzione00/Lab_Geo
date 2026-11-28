# Standard con valore di riferimento e campioni incogniti; si conservano le prime repliche scelte.
d <- observations[observations$replica <= p$repliche, ]
std <- d[d$tipo == "standard", ]
cmp <- d[d$tipo == "campione", ]
stopifnot(nrow(std) > 0, nrow(cmp) > 0, length(unique(std$codice)) >= 5)

# Ripetibilità: deviazione standard delle repliche di ogni standard, combinata su tutti gli standard.
# Taratura: retta delle letture contro i valori di riferimento; distorsione: lettura media meno riferimento.
media_std <- aggregate(cbind(lettura, riferimento) ~ codice, data = std, FUN = mean)
ripetibilita <- if (p$repliche > 1) sqrt(mean(tapply(std$lettura, std$codice, var))) else NA_real_
taratura <- lm(lettura ~ riferimento, data = std)
a <- unname(coef(taratura)[1]); b <- unname(coef(taratura)[2])
distorsione <- media_std$lettura - media_std$riferimento

# Correzione secondo il modello scelto e convalida: ogni standard è escluso a turno, il modello è
# stimato sugli altri e la sua lettura media è corretta e confrontata con il riferimento.
correggi <- function(y, dati) {
  m <- aggregate(cbind(lettura, riferimento) ~ codice, data = dati, FUN = mean)
  switch(p$modello,
    nessuna = y,
    offset = y - mean(m$lettura - m$riferimento),
    lineare = { cf <- coef(lm(lettura ~ riferimento, data = dati)); (y - cf[1]) / cf[2] })
}
convalida <- sapply(media_std$codice, function(k)
  correggi(media_std$lettura[media_std$codice == k], std[std$codice != k, ]) - media_std$riferimento[media_std$codice == k])
media_cmp <- aggregate(lettura ~ codice, data = cmp, FUN = mean)
media_cmp$corretto <- correggi(media_cmp$lettura, std)
s_res <- summary(taratura)$sigma
n_tar <- nrow(std)
sxx <- sum((std$riferimento - mean(std$riferimento))^2)
media_cmp$incertezza <- if (p$modello == "lineare")
  s_res / b * sqrt(1 / p$repliche + 1 / n_tar + (media_cmp$lettura - mean(std$lettura))^2 / (b^2 * sxx)) else
  s_res / sqrt(p$repliche)
metrics <- metric(
  "Standard usati" = nrow(media_std),
  "Repliche per misura" = p$repliche,
  "Ripetibilità [g/kg]" = f(ripetibilita),
  "Pendenza della taratura" = f(b, 5),
  "Intercetta della taratura [g/kg]" = f(a),
  "Distorsione media senza correzione [g/kg]" = f(mean(distorsione)),
  "Errore di convalida (RMSE) [g/kg]" = f(sqrt(mean(convalida^2))),
  "Media dei campioni corretti [g/kg]" = f(mean(media_cmp$corretto), 5)
)
data <- data.frame(codice = media_cmp$codice, lettura_media = round(media_cmp$lettura, 4),
                   corretto = round(media_cmp$corretto, 4), incertezza = round(media_cmp$incertezza, 4))

# Scarti fra lettura e riferimento degli standard, con lo zero dello strumento perfetto e la retta di
# taratura espressa come scarto; valori corretti dei campioni con barre di due incertezze tipo.
g1 <- ggplot(std, aes(x = riferimento, y = lettura - riferimento)) +
  geom_hline(yintercept = 0, linetype = 2, colour = "grey45") +
  geom_abline(slope = b - 1, intercept = a, colour = col_geo[2], linewidth = 1) +
  geom_point(colour = col_geo[1], size = 2.4, alpha = 0.75) +
  labs(title = "Taratura dello spettrometro per Fe₂O₃", subtitle = "Tratteggio: strumento senza errori; linea: taratura stimata",
       x = "Valore di riferimento [g/kg]", y = "Lettura meno riferimento [g/kg]")
media_cmp$codice <- factor(media_cmp$codice, levels = media_cmp$codice[order(media_cmp$corretto)])
g2 <- ggplot(media_cmp, aes(x = codice, y = corretto)) +
  geom_errorbar(aes(ymin = corretto - 2 * incertezza, ymax = corretto + 2 * incertezza), width = 0, colour = col_geo[1]) +
  geom_point(colour = col_geo[2], size = 2.2) +
  coord_flip() + theme(axis.text.y = element_text(size = 10)) +
  labs(title = "Fe₂O₃ corretto nei campioni di affioramento", subtitle = paste("Correzione:", p$modello, "· barre: due incertezze tipo"),
       x = NULL, y = "Fe₂O₃ corretto [g/kg]")
plots <- list(g1, g2)
