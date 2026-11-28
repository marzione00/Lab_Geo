# Sezione: le righe di tipo ancora portano profondità, età e deviazione standard delle datazioni,
# quelle di tipo campione profondità e valore del proxy. L'ancora esclusa è numerata dall'alto.
anc <- observations[observations$tipo == "ancora", ]
cmp <- observations[observations$tipo == "campione", ]
anc <- anc[order(anc$profondita), ]
usate <- if (p$esclusa > 0) anc[-p$esclusa, ] else anc
stopifnot(nrow(usate) >= 3, all(usate$sd_anni > 0), !anyNA(cmp$proxy))

# Modello età-profondità: interpolazione lineare fra le ancore, prolungata oltre le estreme con i segmenti
# terminali, oppure retta dei minimi quadrati pesati con 1/sd². Ogni simulazione estrae le età delle ancore
# dalle loro distribuzioni normali; con l'interpolazione si scartano le simulazioni con età non crescenti.
prolunga <- function(x, y, z) {
  out <- approx(x, y, z)$y
  k <- length(x)
  sopra <- z < x[1]
  sotto <- z > x[k]
  out[sopra] <- y[1] + (z[sopra] - x[1]) * (y[2] - y[1]) / (x[2] - x[1])
  out[sotto] <- y[k] + (z[sotto] - x[k]) * (y[k] - y[k - 1]) / (x[k] - x[k - 1])
  out
}
eta_a <- function(e, z) {
  if (p$modello == "interpolazione") return(prolunga(usate$profondita, e, z))
  b <- lm.wfit(cbind(1, usate$profondita), e, 1 / usate$sd_anni^2)$coefficients
  b[1] + b[2] * z
}
simulazioni <- 2000
k <- nrow(usate)
E <- matrix(rnorm(simulazioni * k, rep(usate$eta_anni, simulazioni), rep(usate$sd_anni, simulazioni)),
            simulazioni, k, byrow = TRUE)
if (p$modello == "interpolazione") E <- E[apply(E, 1, function(e) all(diff(e) > 0)), , drop = FALSE]
stopifnot(nrow(E) >= 50)
z <- c(p$profondita, 720, 880, usate$profondita, cmp$profondita)
A <- t(apply(E, 1, eta_a, z = z))

# Età della profondità scelta; durata dell'intervallo fra 720 e 880 cm calcolata entro ogni
# simulazione oppure con estremi presi da simulazioni diverse; accordo delle ancore con il modello mediano.
q <- function(x) quantile(x, c(0.025, 0.5, 0.975), names = FALSE)
eta_p <- q(A[, 1])
durata <- A[, 3] - A[, 2]
indipendente <- A[, 3] - sample(A[, 2])
mediana <- apply(A, 2, median)
residui <- (mediana[3 + seq_len(k)] - usate$eta_anni) / usate$sd_anni
eta_c <- mediana[-(1:(3 + k))]
fuori <- p$profondita < min(usate$profondita) || p$profondita > max(usate$profondita)
metrics <- metric(
  "Ancore usate" = k,
  "Simulazioni accettate [%]" = f(100 * nrow(E) / simulazioni),
  "Età mediana alla profondità scelta [anni]" = round(eta_p[2]),
  "Limite inferiore al 95% [anni]" = round(eta_p[1]),
  "Limite superiore al 95% [anni]" = round(eta_p[3]),
  "Estrapolazione" = if (fuori) "sì" else "no",
  "Durata dell’intervallo [anni]" = round(median(durata)),
  "Ampiezza al 95% della durata [anni]" = round(diff(q(durata)[c(1, 3)])),
  "Ampiezza al 95% con estremi indipendenti [anni]" = round(diff(q(indipendente)[c(1, 3)])),
  "Tasso di accumulo nell’intervallo [cm per secolo]" = f(100 * (880 - 720) / median(durata)),
  "Scarto normalizzato medio delle ancore" = f(sqrt(mean(residui^2))),
  "Passo temporale massimo fra campioni [anni]" = round(max(diff(eta_c))),
  "Passo temporale minimo fra campioni [anni]" = round(min(diff(eta_c)))
)
data <- data.frame(profondita = cmp$profondita, eta_mediana = round(eta_c), proxy = cmp$proxy)

# Modello età-profondità con la banda al 95% e le ancore; proxy sulla scala del tempo con l'intervallo
# fra 720 e 880 cm; distribuzioni della durata con estremi della stessa simulazione e indipendenti.
fascia <- data.frame(prof = z[-(1:(3 + k))], basso = apply(A[, -(1:(3 + k))], 2, quantile, 0.025),
                     mediana = eta_c, alto = apply(A[, -(1:(3 + k))], 2, quantile, 0.975))
anc$stato <- ifelse(seq_len(nrow(anc)) == p$esclusa, "Esclusa", "Usata")
g1 <- ggplot(fascia, aes(prof)) +
  geom_ribbon(aes(ymin = basso, ymax = alto), fill = col_geo[1], alpha = 0.25) +
  geom_line(aes(y = mediana), colour = col_geo[1], linewidth = 1) +
  geom_pointrange(data = anc, aes(x = profondita, y = eta_anni, ymin = eta_anni - 2 * sd_anni,
                                  ymax = eta_anni + 2 * sd_anni, colour = stato), inherit.aes = FALSE) +
  geom_vline(xintercept = p$profondita, linetype = "dashed", colour = "grey45") +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2]), drop = FALSE) +
  scale_x_reverse() + coord_flip() +
  labs(title = "Modello età-profondità", subtitle = paste("Modello:", p$modello, "· banda al 95% · barre: ±2 sd"),
       x = "Profondità [cm]", y = "Età [anni]")
lim <- median(A[, 2])
lim2 <- median(A[, 3])
g2 <- ggplot(data, aes(eta_mediana, proxy)) +
  annotate("rect", xmin = lim, xmax = lim2, ymin = -Inf, ymax = Inf, fill = col_geo[2], alpha = 0.15) +
  geom_line(colour = "grey60", linewidth = 0.4) + geom_point(colour = col_geo[1], size = 1.2) +
  labs(title = "Proxy sulla scala del tempo",
       subtitle = "Età mediane dei campioni · area: intervallo fra 720 e 880 cm",
       x = "Età [anni]", y = "Suscettività magnetica [10⁻⁸ m³/kg]")
durate <- data.frame(d = c(durata, indipendente),
                     modo = rep(c("Estremi della stessa simulazione", "Estremi indipendenti"),
                                each = length(durata)))
g3 <- ggplot(durate, aes(d, fill = modo)) + geom_density(alpha = 0.45, colour = NA) +
  scale_fill_manual(values = col_geo[1:2]) +
  labs(title = "Durata dell’intervallo", subtitle = "Fra 720 e 880 cm", x = "Durata [anni]",
       y = "Densità")
plots <- list(g1, g2, g3)
