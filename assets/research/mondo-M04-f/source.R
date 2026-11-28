# Istanti degli eventi in minuti dall'inizio dell'osservazione e intervalli fra eventi consecutivi.
t <- sort(observations$tempo)
durata <- 2880
x <- diff(t)
stopifnot(length(x) >= 20, all(x > 0))
cv <- sd(x) / mean(x)

# Esponenziale e Weibull stimate per massima verosimiglianza; la Weibull con forma 1 coincide con
# l'esponenziale. L'AIC confronta i due modelli penalizzando il parametro aggiuntivo; la statistica di
# Kolmogorov-Smirnov è la distanza massima fra la ripartizione empirica e quella esponenziale.
lw <- function(par) -sum(dweibull(x, shape = exp(par[1]), scale = exp(par[2]), log = TRUE))
fw <- optim(c(0, log(mean(x))), lw)
k <- exp(fw$par[1])
s <- exp(fw$par[2])
aic_e <- -2 * sum(dexp(x, 1 / mean(x), log = TRUE)) + 2
aic_w <- 2 * fw$value + 4
xs <- sort(x)
Fx <- pexp(xs, 1 / mean(x))
ks <- max(c(seq_along(xs) / length(xs) - Fx, Fx - (seq_along(xs) - 1) / length(xs)))

# Probabilità di almeno un evento nella finestra w, sapendo che dall'ultimo evento è trascorso t0.
# Per l'esponenziale non dipende da t0; per la Weibull sì. La frequenza osservata usa gli intervalli
# più lunghi di t0 e conta quelli terminati entro t0 + w.
w <- p$finestra
t0 <- p$trascorso
p_esp <- 1 - exp(-w / mean(x))
p_wei <- 1 - exp((t0 / s)^k - ((t0 + w) / s)^k)
lunghi <- x[x > t0]
p_oss <- if (length(lunghi) >= 5) mean(lunghi <= t0 + w) else NA_real_
metrics <- metric(
  "Eventi" = length(t),
  "Tasso medio [eventi per minuto]" = f(length(t) / durata),
  "Intervallo medio [minuti]" = f(mean(x)),
  "Coefficiente di variazione degli intervalli" = f(cv),
  "Forma della Weibull" = f(k),
  "AIC esponenziale meno AIC Weibull" = f(aic_e - aic_w, 3),
  "Statistica di Kolmogorov-Smirnov" = f(ks),
  "Probabilità con l’esponenziale" = f(p_esp),
  "Probabilità con la Weibull" = f(p_wei),
  "Intervalli più lunghi del tempo trascorso" = length(lunghi),
  "Frequenza osservata" = f(p_oss)
)
data <- data.frame(intervallo = seq_along(x), durata = round(x, 4))

# Istogramma degli intervalli con le due densità e funzione di sopravvivenza in scala logaritmica.
griglia <- data.frame(x = seq(min(x), max(x), length.out = 300))
griglia$esponenziale <- dexp(griglia$x, 1 / mean(x))
griglia$weibull <- dweibull(griglia$x, k, s)
dens <- rbind(data.frame(x = griglia$x, y = griglia$esponenziale, modello = "Esponenziale"),
              data.frame(x = griglia$x, y = griglia$weibull, modello = "Weibull"))
g1 <- ggplot(data.frame(x = x), aes(x = x)) +
  geom_histogram(aes(y = after_stat(density)), bins = 30, fill = col_geo[1], alpha = 0.55) +
  geom_line(data = dens, aes(x = x, y = y, colour = modello), linewidth = 1) +
  scale_colour_manual(values = c(Esponenziale = col_geo[2], Weibull = col_geo[3])) +
  coord_cartesian(ylim = c(0, 1.4 * max(hist(x, breaks = 30, plot = FALSE)$density))) +
  labs(title = "Intervalli fra esplosioni successive", subtitle = paste(length(x), "intervalli; forma della Weibull", round(k, 2)),
       x = "Intervallo fra eventi [minuti]", y = "Densità")
sopr <- data.frame(x = sort(x), y = 1 - (seq_along(x) - 0.5) / length(x))
curve <- rbind(data.frame(x = griglia$x, y = exp(-griglia$x / mean(x)), modello = "Esponenziale"),
               data.frame(x = griglia$x, y = exp(-(griglia$x / s)^k), modello = "Weibull"))
g2 <- ggplot(sopr, aes(x = x, y = y)) +
  geom_point(colour = col_geo[1], size = 1.6, alpha = 0.7) +
  geom_line(data = curve, aes(colour = modello), linewidth = 1) +
  geom_vline(xintercept = c(t0, t0 + w), linetype = 2, colour = "grey45") +
  scale_y_log10() + scale_colour_manual(values = c(Esponenziale = col_geo[2], Weibull = col_geo[3])) +
  labs(title = "Funzione di sopravvivenza degli intervalli", subtitle = "Tratteggi: tempo trascorso e fine della finestra",
       x = "Intervallo [minuti]", y = "Quota di intervalli più lunghi")
plots <- list(g1, g2)
