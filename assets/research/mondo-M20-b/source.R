# Crateri con diametro di almeno 500 m contati in aree campione di due unità: per ogni unità il conteggio, l'esposizione in km², la distanza dal cratere maggiore e l’unità geologica.
d <- observations
stopifnot(all(c("crateri", "superficie_km2", "distanza_km", "unita_geologica") %in% names(d)), all(d$crateri >= 0), all(d$superficie_km2 > 0),
          all(d$unita_geologica %in% c("pianura antica", "colata recente")))
dd <- data.frame(y = d$crateri, e = d$superficie_km2, x = d$distanza_km, g = factor(d$unita_geologica, c("pianura antica", "colata recente")))

# Modello lineare sui conteggi o sui tassi, oppure modello con legame logaritmico e varianza di Poisson,
# con dispersione fissata a 1 o stimata; l'esposizione entra come offset log(e) oppure viene ignorata.
rhs <- if (p$modello == "completo") "x + g" else "g"
off <- p$esposizione == "considerata"
lineare <- p$famiglia == "lineare"
fit <- if (lineare) lm(as.formula(paste(if (off) "I(y / e)" else "y", "~", rhs)), data = dd) else
  glm(as.formula(paste("y ~", rhs, if (off) "+ offset(log(e))" else "")),
      family = if (p$famiglia == "poisson") poisson() else quasipoisson(), data = dd)

# Rapporto fra i tassi dei due gruppi e variazione percentuale per 100 km, con intervalli di Wald al
# 95%; parametro di dispersione di Pearson; conteggio previsto per 500 km² della colata recente a 100 km dal cratere maggiore.
z <- qnorm(0.975)
bg <- paste0("g", levels(dd$g)[2])
nuovo <- data.frame(x = 100, g = factor("colata recente", levels(dd$g)), e = 500)
if (lineare) {
  mu <- fitted(fit) * if (off) dd$e else 1
  medio <- data.frame(x = mean(dd$x), g = factor(levels(dd$g), levels(dd$g)), e = mean(dd$e))
  m2 <- predict(fit, medio)
  rr <- c(m2[[2]] / m2[[1]], NA_real_, NA_real_)
  dx <- NA_real_
  disp <- NA_real_
  prev <- as.numeric(predict(fit, nuovo, interval = "confidence")) * if (off) nuovo$e else 1
} else {
  mu <- fitted(fit)
  rr <- exp(coef(fit)[[bg]] + c(0, -1, 1) * z * sqrt(vcov(fit)[bg, bg]))
  dx <- if (p$modello == "completo") 100 * (exp(coef(fit)[["x"]] * 100) - 1) else NA_real_
  disp <- sum(residuals(fit, type = "pearson")^2) / df.residual(fit)
  pr <- predict(fit, nuovo, se.fit = TRUE)
  prev <- exp(pr$fit + c(0, -1, 1) * z * pr$se.fit)
}
metrics <- metric(
  "Unità" = nrow(dd),
  "Conteggio totale" = sum(dd$y),
  "Media dei conteggi" = f(mean(dd$y)),
  "Varianza dei conteggi" = f(var(dd$y)),
  "Rapporto fra i tassi colata recente/pianura antica" = f(rr[1]),
  "Limite inferiore al 95%" = f(rr[2]),
  "Limite superiore al 95%" = f(rr[3]),
  "Variazione per 100 km di distanza [%]" = f(dx),
  "Parametro di dispersione" = f(disp),
  "Unità con previsione negativa" = sum(mu < 0),
  "Conteggio previsto per 500 km² della colata recente a 100 km dal cratere maggiore" = f(prev[1]),
  "Limite inferiore della previsione" = f(prev[2]),
  "Limite superiore della previsione" = f(prev[3])
)
mu <- pmax(mu, 0.05)
data <- data.frame(d, previsto = round(mu, 3), residuo_pearson = round((dd$y - mu) / sqrt(mu), 3))

# Tassi osservati e curve stimate per gruppo; residui di Pearson contro i valori attesi; frequenze osservate
# dei conteggi confrontate con quelle attese sommando le probabilità di Poisson delle singole unità.
nome <- c(lineare = "lineare", poisson = "di Poisson", quasipoisson = "di quasi-Poisson")[[p$famiglia]]
griglia <- expand.grid(x = seq(min(dd$x), max(dd$x), length.out = 60), g = levels(dd$g))
griglia$g <- factor(griglia$g, levels(dd$g))
griglia$e <- mean(dd$e)
curva <- predict(fit, griglia, type = "response")
griglia$tasso <- if (lineare && off) curva else curva / griglia$e
colori <- setNames(col_geo[1:2], levels(dd$g))
g1 <- ggplot(dd, aes(x, y / e, colour = g)) + geom_point(alpha = 0.7, size = 2) +
  geom_line(data = griglia, aes(x, tasso, colour = g), linewidth = 1.1) +
  geom_hline(yintercept = 0, colour = "grey60") + scale_colour_manual(values = colori) +
  labs(title = "Tassi osservati e stimati", subtitle = paste("Modello", nome, "· esposizione", p$esposizione),
       x = "Distanza dal cratere maggiore [km]", y = "Crateri per km²", colour = NULL)
res <- data.frame(mu = mu, r = (dd$y - mu) / sqrt(mu), g = dd$g)
g2 <- ggplot(res, aes(mu, r, colour = g)) +
  geom_hline(yintercept = c(-2, 0, 2), colour = c("grey70", "grey50", "grey70")) +
  geom_point(alpha = 0.7, size = 2) + scale_x_log10() + scale_colour_manual(values = colori) +
  labs(title = "Residui di Pearson", subtitle = "Scarto diviso per la radice del conteggio atteso",
       x = "Conteggio atteso (scala logaritmica)", y = "Residuo di Pearson", colour = NULL)
qmax <- floor(quantile(dd$y, 0.98))
w <- max(1, ceiling((qmax + 1) / min(45, max(8, nrow(dd) / 3))))
k <- 0:max(dd$y)
classe <- (k %/% w) * w
fr <- data.frame(k = rep(sort(unique(classe)), 2) + (w - 1) / 2,
                 n = c(tapply(tabulate(dd$y + 1, length(k)), classe, sum),
                       tapply(sapply(k, function(j) sum(dpois(j, mu))), classe, sum)),
                 tipo = factor(rep(c("Osservate", "Attese con Poisson"), each = length(unique(classe))),
                               c("Osservate", "Attese con Poisson")))
g3 <- ggplot(fr[fr$k <= qmax, ], aes(k, n, fill = tipo)) +
  geom_col(position = position_dodge(width = 0.8 * w), width = 0.75 * w) +
  scale_fill_manual(values = c("Osservate" = "#122D3B", "Attese con Poisson" = col_geo[2])) +
  labs(title = "Frequenze dei conteggi",
       subtitle = if (w == 1) "Unità con ciascun conteggio, osservate e attese" else
         paste("Unità per classi di", w, "valori di conteggio, osservate e attese"),
       x = "Crateri per area campione", y = "Unità", fill = NULL)
plots <- list(g1, g2, g3)
