# Magnitudine ridotta a distanza unitaria dall’osservatore;
# selezione per distanza dalla stella e per ramo dell’orbita.
observations$ridotta <- observations$magnitudine - 5 * log10(observations$delta_UA)
ramo <- switch(p$ramo, entrambi = rep(TRUE, nrow(observations)),
               prima = observations$giorni < 0, dopo = observations$giorni > 0)
data <- observations[observations$r_UA <= p$rmax & ramo, ]
stopifnot(nrow(data) >= 5)

# Legge di attività: la magnitudine ridotta è lineare in log r con pendenza 2,5 n.
fit <- lm(ridotta ~ log10(r_UA), data = data)
s <- summary(fit)$coefficients
n_stima <- s[2, 1] / 2.5
n_se <- s[2, 2] / 2.5
estremi <- n_stima + c(-1, 1) * qt(0.975, fit$df.residual) * n_se
data$residuo <- residuals(fit)
metrics <- metric(
  "Osservazioni usate" = nrow(data),
  "Indice di attività n" = f(n_stima),
  "Intervallo al 95% di n" = paste(trimws(f(estremi[1])), "-", trimws(f(estremi[2]))),
  "Magnitudine assoluta H" = f(s[1, 1]),
  "Deviazione standard dei residui [mag]" = f(sigma(fit))
)

# Magnitudine ridotta contro log r con la retta stimata (asse invertito come nelle curve di luce)
# e residui nel tempo per le osservazioni usate.
tutti <- observations
tutti$usata <- ifelse(tutti$r_UA <= p$rmax & ramo, "Usata nella stima", "Esclusa")
retta <- data.frame(r_UA = range(data$r_UA))
retta$ridotta <- predict(fit, newdata = retta)
g1 <- ggplot(tutti, aes(x = r_UA, y = ridotta)) +
  geom_point(aes(colour = usata), size = 1.8, alpha = 0.8) +
  geom_line(data = retta, colour = col_geo[2], linewidth = 1) +
  scale_x_log10() + scale_y_reverse() +
  scale_colour_manual(values = c("Usata nella stima" = col_geo[1], "Esclusa" = "grey65")) +
  labs(title = "Magnitudine ridotta della cometa Clio",
       subtitle = paste0("Retta stimata: n = ", format(round(n_stima, 2), decimal.mark = ",")),
       x = "Distanza dalla stella r [UA, scala logaritmica]", y = "m - 5 log Δ", colour = NULL)
g2 <- ggplot(data, aes(x = giorni, y = residuo)) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_point(colour = col_geo[1], size = 1.8) +
  labs(title = "Residui della legge di attività", subtitle = "Osservazioni usate nella stima",
       x = "Giorni dal perielio", y = "Residuo [mag]")
plots <- list(g1, g2)
