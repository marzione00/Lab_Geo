# Datazioni al radiocarbonio dello stesso livello di torba: ogni riga è un'analisi con età ed errore standard analitico (1σ) in anni BP.
d <- observations
stopifnot(all(c("analisi", "eta", "sigma") %in% names(d)), !anyNA(d$eta), all(d$sigma > 0), nrow(d) >= 4)

# Media pesata con pesi 1/σ², errore standard interno e MSWD; esclusione iterativa facoltativa
# dell'analisi con lo scarto normalizzato più grande finché tutti gli scarti restano sotto la soglia.
pesata <- function(x, s) {
  w <- 1 / s^2
  m <- sum(w * x) / sum(w)
  list(m = m, se = sqrt(1 / sum(w)), mswd = sum(w * (x - m)^2) / (length(x) - 1))
}
usa <- rep(TRUE, nrow(d))
if (p$esclusione == "iterativa") repeat {
  r <- pesata(d$eta[usa], d$sigma[usa])
  z <- abs(d$eta - r$m) / d$sigma
  z[!usa] <- 0
  if (max(z) <= p$soglia || sum(usa) <= 4) break
  usa[which.max(z)] <- FALSE
}
r <- pesata(d$eta[usa], d$sigma[usa])
gl <- sum(usa) - 1

# Incertezza al 95%: interna con il quantile normale, oppure esterna, moltiplicata per la radice dell'MSWD
# quando supera 1 e con il quantile di Student; la parte sistematica si somma in quadratura.
esterna <- p$incertezza == "esterna" && r$mswd > 1
semi_analitica <- if (esterna) qt(0.975, gl) * r$se * sqrt(r$mswd) else qnorm(0.975) * r$se
semi <- sqrt(semi_analitica^2 + (qnorm(0.975) * p$sistematica / 100 * r$m)^2)
eccesso <- if (r$mswd <= 1) 0 else uniroot(function(t) pesata(d$eta[usa], sqrt(d$sigma[usa]^2 + t^2))$mswd - 1,
                                         c(0, 10 * sd(d$eta[usa]) + max(d$sigma)))$root
metrics <- metric(
  "Analisi" = nrow(d),
  "Analisi usate" = sum(usa),
  "Analisi escluse" = sum(!usa),
  "Media pesata [anni BP]" = f(r$m, 5),
  "Errore standard interno [anni BP]" = f(r$se, 3),
  "Semiampiezza al 95% [anni BP]" = f(semi, 3),
  "MSWD" = f(r$mswd),
  "Limite superiore accettabile dell’MSWD" = f(1 + 2 * sqrt(2 / gl)),
  "p del test chi quadrato" = if (pchisq(r$mswd * gl, gl, lower.tail = FALSE) < 0.001) "< 0.001" else
    f(pchisq(r$mswd * gl, gl, lower.tail = FALSE), 2),
  "Dispersione in eccesso [anni BP]" = f(eccesso, 3),
  "Media aritmetica [anni BP]" = f(mean(d$eta[usa]), 5),
  "Mediana [anni BP]" = f(median(d$eta[usa]), 5)
)
data <- data.frame(d, usata = usa, scarto_normalizzato = round((d$eta - r$m) / d$sigma, 3))

# Età ordinate con barre a 2σ e fascia della media; densità come somma di curve normali; grafico radiale
# semplificato, con lo scarto normalizzato in funzione della precisione 1/σ.
o <- order(d$eta)
pt <- data.frame(rango = seq_along(o), eta = d$eta[o], sigma = d$sigma[o],
                 stato = ifelse(usa[o], "Usata", "Esclusa"))
g1 <- ggplot(pt, aes(rango, eta, colour = stato)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = r$m - semi, ymax = r$m + semi, fill = col_geo[1],
           alpha = 0.15) +
  geom_hline(yintercept = r$m, colour = col_geo[1]) +
  geom_errorbar(aes(ymin = eta - 2 * sigma, ymax = eta + 2 * sigma), width = 0) + geom_point(size = 2) +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2])) +
  labs(title = "Età ordinate", subtitle = "Barre: ±2σ · fascia: media pesata con semiampiezza al 95%",
       x = "Rango", y = "Età [anni BP]")
griglia <- seq(min(d$eta - 3 * d$sigma), max(d$eta + 3 * d$sigma), length.out = 400)
dens <- function(sel) sapply(griglia, function(t) mean(dnorm(t, d$eta[sel], d$sigma[sel])))
dd <- data.frame(eta = rep(griglia, 2), densita = c(dens(rep(TRUE, nrow(d))), dens(usa)),
                 insieme = rep(c("Tutte le analisi", "Analisi usate"), each = length(griglia)))
g2 <- ggplot(dd, aes(eta, densita, colour = insieme)) + geom_line(linewidth = 1) +
  geom_vline(xintercept = r$m, linetype = "dashed", colour = "grey40") +
  scale_colour_manual(values = c("Tutte le analisi" = col_geo[2], "Analisi usate" = "#122D3B")) +
  labs(title = "Densità delle età", subtitle = "Somma di curve normali · tratteggio: media pesata",
       x = "Età [anni BP]", y = "Densità")
radiale <- data.frame(prec = 1 / d$sigma, z = (d$eta - r$m) / d$sigma, stato = ifelse(usa, "Usata", "Esclusa"))
g3 <- ggplot(radiale, aes(prec, z, colour = stato)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = -2, ymax = 2, fill = "grey80", alpha = 0.3) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2])) +
  labs(title = "Scarti normalizzati", subtitle = "Fascia: ±2 · ascissa: precisione dell’analisi",
       x = "Precisione 1/σ [1/anni BP]", y = "(età − media pesata) / σ")
plots <- list(g1, g2, g3)
