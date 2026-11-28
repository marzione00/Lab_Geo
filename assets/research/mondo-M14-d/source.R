# Carico di neve massimo annuale: un massimo per anno. L'analisi usa gli ultimi p$anni anni disponibili.
d <- observations[order(observations$anno), ]
d <- tail(d, p$anni)
x <- d$massimo
n <- length(x)
stopifnot(n >= 10, !anyNA(x))

# Log-verosimiglianza negativa della GEV, con forma xi; per xi = 0 coincide con quella della Gumbel.
# La stima parte dai momenti della Gumbel e cerca il minimo con optim.
nll <- function(q, x) {
  mu <- q[1]; s <- exp(q[2]); xi <- q[3]; z <- (x - mu) / s
  if (abs(xi) > 1) return(1e10)
  if (abs(xi) < 1e-8) return(length(x) * log(s) + sum(z) + sum(exp(-z)))
  t <- 1 + xi * z
  if (any(t <= 0)) return(1e10)
  length(x) * log(s) + (1 + 1 / xi) * sum(log(t)) + sum(t^(-1 / xi))
}
stima <- function(x, modello) {
  s0 <- sqrt(6) * sd(x) / pi
  m0 <- mean(x) - 0.5772 * s0
  if (modello == "gumbel") {
    o <- optim(c(m0, log(s0)), function(q) nll(c(q, 0), x))
    return(c(o$par[1], exp(o$par[2]), 0, o$value))
  }
  o <- optim(c(m0, log(s0), 0.05), nll, x = x, control = list(maxit = 2000))
  c(o$par[1], exp(o$par[2]), o$par[3], o$value)
}
livello <- function(q, T) {
  y <- -log(1 - 1 / T)
  if (abs(q[3]) < 1e-8) q[1] - q[2] * log(y) else q[1] - q[2] / q[3] * (1 - y^(-q[3]))
}
simula <- function(q, n) {
  y <- -log(runif(n))
  if (abs(q[3]) < 1e-8) q[1] - q[2] * log(y) else q[1] + q[2] / q[3] * (y^(-q[3]) - 1)
}

# Stima del modello scelto e confronto delle due stime con l'AIC; bootstrap parametrico: 300 serie della
# stessa lunghezza simulate dal modello stimato, ristimate, danno l'intervallo dei livelli di ritorno.
q <- stima(x, p$modello)
gum <- stima(x, "gumbel")
gev <- stima(x, "gev")
periodi <- exp(seq(log(1.1), log(max(1000, p$tempo)), length.out = 40))
boot <- t(replicate(300, {
  qb <- stima(simula(q, n), p$modello)
  sapply(c(p$tempo, periodi), livello, q = qb)
}))
ci <- quantile(boot[, 1], c(0.025, 0.975), names = FALSE)
ripartizione <- function(v) {
  z <- (v - q[1]) / q[2]
  if (abs(q[3]) < 1e-8) return(exp(-exp(-z)))
  t <- 1 + q[3] * z
  if (t <= 0) return(if (q[3] < 0) 1 else 0)
  exp(-t^(-1 / q[3]))
}
Fmax <- ripartizione(max(x))
metrics <- metric(
  "Anni analizzati" = n,
  "Posizione [kN/m²]" = f(q[1]),
  "Scala [kN/m²]" = f(q[2]),
  "Forma" = f(q[3], 2),
  "AIC del GEV meno AIC della Gumbel" = f(2 * (gev[4] + 3) - 2 * (gum[4] + 2), 2),
  "Livello di ritorno [kN/m²]" = f(livello(q, p$tempo)),
  "Limite inferiore al 95% [kN/m²]" = f(ci[1]),
  "Limite superiore al 95% [kN/m²]" = f(ci[2]),
  "Massimo osservato [kN/m²]" = f(max(x)),
  "Tempo di ritorno del massimo osservato [anni]" =
    if (Fmax < 1) f(1 / (1 - Fmax)) else "oltre il limite superiore",
  "Limite superiore della distribuzione [kN/m²]" = if (q[3] < 0) f(q[1] - q[2] / q[3]) else "assente",
  "Probabilità di almeno un superamento in 50 anni [%]" =
    f(100 * (1 - (1 - 1 / p$tempo)^50))
)
data <- data.frame(anno = d$anno, massimo = x, rango = rank(-x, ties.method = "first"),
                   periodo_empirico = round((n + 1) / rank(-x, ties.method = "first"), 2))

# Livelli di ritorno stimati con la banda bootstrap e i massimi osservati in posizione di Weibull;
# serie dei massimi annuali; quantili del modello contro valori osservati.
curva <- data.frame(T = periodi, z = sapply(periodi, livello, q = q),
                    basso = apply(boot[, -1], 2, quantile, 0.025),
                    alto = apply(boot[, -1], 2, quantile, 0.975))
g1 <- ggplot(curva, aes(T)) +
  geom_ribbon(aes(ymin = basso, ymax = alto), fill = col_geo[1], alpha = 0.2) +
  geom_line(aes(y = z), colour = col_geo[1], linewidth = 1) +
  geom_point(data = data, aes(periodo_empirico, massimo), colour = col_geo[2], size = 1.8) +
  geom_vline(xintercept = p$tempo, linetype = "dashed", colour = "grey45") +
  scale_x_log10() +
  labs(title = "Livelli di ritorno del carico di neve",
       subtitle = paste("Modello", p$modello, "· banda bootstrap al 95% · punti: massimi osservati"),
       x = "Tempo di ritorno [anni]", y = "Carico [kN/m²]")
g2 <- ggplot(d, aes(anno, massimo)) +
  geom_segment(aes(xend = anno, yend = min(massimo)), colour = "grey70") +
  geom_point(colour = col_geo[1], size = 1.8) +
  geom_hline(yintercept = livello(q, p$tempo), colour = col_geo[2], linetype = "dashed") +
  labs(title = "Massimi annuali", subtitle = paste("Tratteggio: livello di ritorno a", p$tempo, "anni"),
       x = "Anno", y = "Carico [kN/m²]")
qq <- data.frame(teorico = sapply(seq_len(n) / (n + 1), function(pr) livello(q, 1 / (1 - pr))),
                 osservato = sort(x))
g3 <- ggplot(qq, aes(teorico, osservato)) + geom_abline(slope = 1, intercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2) +
  labs(title = "Quantili del modello e osservati", subtitle = paste("Modello", p$modello),
       x = "Quantile del modello", y = "Valore osservato")
plots <- list(g1, g2, g3)
