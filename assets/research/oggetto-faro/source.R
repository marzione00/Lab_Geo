# Selezione delle epoche entro la durata scelta; il tempo è espresso in unità di 10^7 secondi.
sel <- observations[observations$giorno <= p$giorni, ]
stopifnot(nrow(sel) >= 6)
t <- sel$toa_s / 1e7
w <- 1 / (sel$errore_us * 1e-6)^2

# Modello di fase: numero dell’impulso come polinomio del tempo, pesato con l’inverso della varianza.
grado <- c(lineare = 1, quadratico = 2, cubico = 3)[[p$modello]]
fit <- lm(sel$impulso ~ poly(t, grado, raw = TRUE), weights = w)
b <- coef(fit)
nu <- b[[2]] / 1e7
nudot <- if (grado >= 2) 2 * b[[3]] / 1e14 else 0
residui_us <- residuals(fit) / nu * 1e6

# Grandezze fisiche dai parametri di rotazione: periodo, sua derivata,
# età caratteristica e campo di dipolo magnetico.
P <- 1 / nu
Pdot <- -nudot / nu^2
chi2 <- sum((residui_us / sel$errore_us)^2) / (nrow(sel) - grado - 1)
data <- data.frame(giorno = sel$giorno, residuo_us = residui_us, errore_us = sel$errore_us)
metrics <- metric(
  "Tempi di arrivo usati" = nrow(sel),
  "Periodo [ms]" = format(P * 1e3, digits = 12),
  "Derivata del periodo" = if (grado >= 2) formatC(Pdot, format = "e", digits = 3) else "non stimata",
  "Età caratteristica [anni]" = if (grado >= 2) f(P / (2 * Pdot) / 3.15576e7) else "non stimata",
  "Campo di dipolo [G]" = if (grado >= 2) format(3.2e19 * sqrt(P * Pdot), digits = 3) else "non stimato",
  "Scarto quadratico medio dei residui [µs]" = format(sqrt(mean(residui_us^2)), digits = 3),
  "Chi quadrato ridotto" = format(chi2, digits = 3)
)

# Residui di temporizzazione con le barre d’errore di misura e loro distribuzione normalizzata.
g1 <- ggplot(data, aes(x = giorno, y = residuo_us)) +
  geom_hline(yintercept = 0, colour = "grey50") +
  geom_errorbar(aes(ymin = residuo_us - errore_us, ymax = residuo_us + errore_us),
                colour = col_geo[1], width = 0) +
  geom_point(colour = col_geo[1], size = 1.8) +
  labs(title = "Residui di temporizzazione", subtitle = paste("Modello", p$modello, "della fase"),
       x = "Giorno dall’epoca di riferimento", y = "Residuo [microsecondi]")
g2 <- ggplot(data, aes(x = residuo_us / errore_us)) +
  geom_histogram(bins = 15, fill = col_geo[1], colour = NA) +
  labs(title = "Residui normalizzati", subtitle = "Residuo diviso per l’incertezza di misura",
       x = "Residuo / errore", y = "Tempi di arrivo")
plots <- list(g1, g2)
