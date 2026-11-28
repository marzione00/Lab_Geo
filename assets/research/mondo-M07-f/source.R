# Coppie la portata e la concentrazione dei sedimenti: entrambe positive e distribuite su più ordini di grandezza;
# si conservano le osservazioni fino al valore massimo scelto della portata.
d <- data.frame(x = observations$portata_m3s, y = observations$concentrazione_mgL)
stopifnot(all(d$x > 0), all(d$y > 0))
d <- d[d$x <= p$xmax, ]
stopifnot(nrow(d) >= 10)
logscala <- p$scala == "logaritmica"
d$X <- if (logscala) log10(d$x) else d$x
d$Y <- if (logscala) log10(d$y) else d$y

# Minimi quadrati su tutte le coppie; la distanza di Cook misura quanto ciascuna osservazione
# sposta la retta, e la soglia 4/n segnala quelle influenti.
fit_tutte <- lm(Y ~ X, data = d)
d$cook <- cooks.distance(fit_tutte)
d$influente <- d$cook > 4 / nrow(d)
usate <- if (p$influenti == "escluse") d[!d$influente, ] else d
fit <- lm(Y ~ X, data = usate)
s <- summary(fit)$coefficients

# Previsione con intervallo al 95% nel valore scelto. Nel piano dei logaritmi la retta stima la
# mediana: il fattore di Duan, media di 10 elevato ai residui, la riporta alla media.
nuovo <- data.frame(X = if (logscala) log10(p$x0) else p$x0)
pr <- predict(fit, nuovo, interval = "prediction", level = 0.95)
duan <- if (logscala) mean(10^residuals(fit)) else 1
if (logscala) pr <- 10^pr
metrics <- metric(
  "Osservazioni usate" = nrow(usate),
  "Pendenza" = f(s[2, 1]),
  "Errore standard della pendenza" = f(s[2, 2], 2),
  "R quadro" = f(summary(fit)$r.squared),
  "Osservazioni influenti" = sum(d$influente),
  "Concentrazione prevista [mg/L]" = f(pr[1]),
  "Limite inferiore al 95%" = f(pr[2]),
  "Limite superiore al 95%" = f(pr[3]),
  "Fattore di Duan" = f(duan),
  "Estrapolazione" = if (p$x0 > max(d$x) || p$x0 < min(d$x)) "sì" else "no"
)
data <- data.frame(d[, c("x", "y")], cook = round(d$cook, 4), influente = d$influente)
names(data)[1:2] <- c("portata_m3s", "concentrazione_mgL")

# Dati, retta stimata e banda di previsione nelle unità originali; residui contro valori stimati.
griglia <- data.frame(X = seq(min(d$X), max(d$X), length.out = 200))
banda <- as.data.frame(predict(fit, griglia, interval = "prediction", level = 0.95))
banda$x <- if (logscala) 10^griglia$X else griglia$X
if (logscala) banda[, c("fit", "lwr", "upr")] <- 10^banda[, c("fit", "lwr", "upr")]
d$stato <- ifelse(d$influente, "Influente (Cook > 4/n)", "Regolare")
g1 <- ggplot(d, aes(x = x, y = y)) +
  geom_ribbon(data = banda, aes(x = x, ymin = lwr, ymax = upr), inherit.aes = FALSE,
              fill = col_geo[1], alpha = 0.15) +
  geom_line(data = banda, aes(x = x, y = fit), colour = col_geo[2], linewidth = 1) +
  geom_point(aes(colour = stato), size = 2.4, alpha = 0.85) +
  scale_colour_manual(values = c("Influente (Cook > 4/n)" = col_geo[2], "Regolare" = col_geo[1])) +
  labs(title = "Curva di torbidità dei fiumi di Cassini f", subtitle = paste("Scala", p$scala, "· banda: previsione al 95%"),
       x = "Portata [m³/s]", y = "Sedimenti in sospensione [mg/L]")
if (logscala) g1 <- g1 + scale_x_log10() + scale_y_log10()
usate$stimato <- fitted(fit)
usate$residuo <- residuals(fit)
g2 <- ggplot(usate, aes(x = stimato, y = residuo)) +
  geom_hline(yintercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2.2, alpha = 0.85) +
  labs(title = "Residui del modello", subtitle = if (logscala) "Unità logaritmiche (log10)" else "Unità originali",
       x = "Valore stimato", y = "Residuo")
plots <- list(g1, g2)
