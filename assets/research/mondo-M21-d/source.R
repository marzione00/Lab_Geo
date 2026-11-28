# Alberi con cicatrici da caduta massi nei boschi di versante: per ogni unità il numero di alberi con cicatrici da caduta massi negli ultimi 50 anni e il numero di alberi campionati; la colonna fonte distingue le unità analoghe dalle locali.
d <- observations
stopifnot(all(c("alberi_con_cicatrici", "alberi_campionati", "fonte") %in% names(d)), all(d$alberi_con_cicatrici >= 0), all(d$alberi_campionati > 0),
          all(d$fonte %in% c("analogo", "locale")), any(d$fonte == "locale"), sum(d$fonte == "analogo") >= 3)
tasso <- "proporzione" == "tasso"
if (!tasso) stopifnot(all(d$alberi_con_cicatrici <= d$alberi_campionati))
an <- d[d$fonte == "analogo", ]
k <- sum(d$alberi_con_cicatrici[d$fonte == "locale"])
n <- sum(d$alberi_campionati[d$fonte == "locale"])

# Distribuzione a priori uniforme, di Jeffreys oppure ricavata dalle unità analoghe con il metodo dei
# momenti: la varianza fra le unità è quella delle stime al netto della varianza media di campionamento, e il
# peso moltiplica entrambi i parametri. La distribuzione a posteriori coniugata somma i dati locali.
r <- an$alberi_con_cicatrici / an$alberi_campionati
m <- mean(r)
v <- max(var(r) - mean(if (tasso) m / an$alberi_campionati else m * (1 - m) / an$alberi_campionati), 0.1 * var(r))
if (p$priori == "analoghi") {
  if (tasso) {
    a0 <- m^2 / v
    b0 <- m / v
  } else {
    s <- m * (1 - m) / min(v, 0.9 * m * (1 - m)) - 1
    a0 <- m * s
    b0 <- (1 - m) * s
  }
  a0 <- p$peso * a0
  b0 <- p$peso * b0
} else {
  a0 <- if (p$priori == "uniforme") 1 else 0.5
  b0 <- if (tasso) 0 else a0
}
a1 <- a0 + k
b1 <- b0 + if (tasso) n else n - k
media_esatta <- if (tasso) a1 / b1 else a1 / (a1 + b1)

# Calcolo della distribuzione a posteriori in forma chiusa, su una griglia di 2000 valori oppure con
# l'algoritmo di Metropolis sul logaritmo del tasso o sul logit della proporzione; le stesse grandezze
# derivano poi dalla distribuzione ottenuta: media, intervallo al 95%, probabilità oltre la soglia e
# distribuzione predittiva degli eventi in 5 nuovi alberi.
lpriori <- function(t) (a0 - 1) * log(t) + if (tasso) -b0 * t else (b0 - 1) * log(1 - t)
lverosim <- function(t) k * log(t) + if (tasso) -n * t else (n - k) * log(1 - t)
pred <- function(j, a, b, mm) if (tasso) dnbinom(j, size = a, prob = b / (b + mm)) else
  exp(lchoose(mm, j) + lbeta(j + a, mm - j + b) - lbeta(a, b))
verosim_futuro <- function(j, t) if (tasso) dpois(j, t * 5) else dbinom(j, 5, t)
jmax <- if (tasso) qnbinom(0.999, size = a1, prob = b1 / (b1 + 5)) + 1 else 5
accettazione <- NA_real_
if (p$metodo == "coniugata") {
  media <- media_esatta
  lim <- if (tasso) qgamma(c(0.025, 0.975), a1, b1) else qbeta(c(0.025, 0.975), a1, b1)
  oltre <- if (tasso) pgamma(0.3, a1, b1, lower.tail = FALSE) else pbeta(0.3, a1, b1, lower.tail = FALSE)
  pf <- pred(0:jmax, a1, b1, 5)
} else {
  if (p$metodo == "griglia") {
    th <- (seq_len(2000) - 0.5) / 2000 * if (tasso) qgamma(0.99999, a1, b1) * 1.2 else 1
    lp <- lpriori(th) + lverosim(th)
    w <- exp(lp - max(lp))
    w <- w / sum(w)
    cdf <- cumsum(w)
    lim <- th[c(which(cdf >= 0.025)[1], which(cdf >= 0.975)[1])]
  } else {
    da_z <- function(z) if (tasso) exp(z) else plogis(z)
    lz <- function(z) lpriori(da_z(z)) + lverosim(da_z(z)) + if (tasso) z else log(da_z(z) * (1 - da_z(z)))
    passo <- 2.4 * sqrt(if (tasso) 1 / a1 else 1 / a1 + 1 / b1)
    z <- numeric(p$iterazioni)
    z[1] <- if (tasso) log((k + 0.5) / n) else qlogis((k + 0.5) / (n + 1))
    l_att <- lz(z[1])
    acc <- 0
    for (i in 2:p$iterazioni) {
      prop <- z[i - 1] + rnorm(1, 0, passo)
      l_prop <- lz(prop)
      if (log(runif(1)) < l_prop - l_att) {
        z[i] <- prop
        l_att <- l_prop
        acc <- acc + 1
      } else z[i] <- z[i - 1]
    }
    th <- da_z(z[-seq_len(p$iterazioni %/% 10)])
    w <- rep(1 / length(th), length(th))
    lim <- as.numeric(quantile(th, c(0.025, 0.975)))
    accettazione <- acc / (p$iterazioni - 1)
  }
  media <- sum(w * th)
  oltre <- sum(w[th > 0.3])
  pf <- sapply(0:jmax, function(j) sum(w * verosim_futuro(j, th)))
}
pf_puntuale <- verosim_futuro(0:jmax, k / n)
conflitto <- NA_real_
if (p$priori == "analoghi") {
  coda <- if (tasso) c(pnbinom(k - 1, size = a0, prob = b0 / (b0 + n), lower.tail = FALSE),
                       pnbinom(k, size = a0, prob = b0 / (b0 + n))) else
    c(sum(pred(k:n, a0, b0, n)), sum(pred(0:k, a0, b0, n)))
  conflitto <- min(1, 2 * min(coda))
}
metrics <- metric(
  "Unità analoghe" = nrow(an),
  "Alberi con cicatrici nel bosco locale" = k,
  "Alberi campionati nel bosco locale" = n,
  "Stima di massima verosimiglianza [frazione]" = f(k / n),
  "Media a priori [frazione]" = f(if (tasso) a0 / b0 else a0 / (a0 + b0)),
  "Informazione a priori equivalente [alberi]" = f(if (tasso) b0 else a0 + b0),
  "Media a posteriori [frazione]" = f(media),
  "Limite inferiore al 95%" = f(lim[1]),
  "Limite superiore al 95%" = f(lim[2]),
  "Probabilità a posteriori oltre una frazione di 0,3" = f(oltre),
  "Probabilità di almeno un albero con cicatrici in 5 nuovi alberi" = f(1 - pf[1]),
  "Stessa probabilità con la stima puntuale" = f(1 - pf_puntuale[1]),
  "Probabilità a priori di un risultato così estremo" = if (is.finite(conflitto) && conflitto < 0.001) "< 0.001" else
    f(conflitto, 2),
  "Scarto dalla media esatta [%]" = f(round(100 * (media - media_esatta) / media_esatta, 3) + 0, 2),
  "Tasso di accettazione" = f(accettazione, 2)
)
data <- data.frame(d, stima = round(d$alberi_con_cicatrici / d$alberi_campionati, 5))

# Distribuzioni a priori, verosimiglianza normalizzata e distribuzione a posteriori con l'intervallo al 95%;
# stime delle unità analoghe e dell'unità locale con intervalli di Jeffreys; distribuzione predittiva degli
# eventi in 5 nuovi alberi confrontata con quella della stima puntuale.
dens <- function(x, a, b) if (tasso) dgamma(x, a, b) else dbeta(x, a, b)
qq <- function(q, a, b) if (tasso) qgamma(q, a, b) else qbeta(q, a, b)
propria <- b0 > 0
xmax <- max(qq(0.999, a1, b1), qq(0.999, k + 1, if (tasso) n else n - k + 1),
            if (propria) qq(0.99, a0, b0) else 0)
if (!tasso) xmax <- min(1, xmax)
xs <- seq(xmax / 400, xmax, length.out = 400)
curve <- data.frame(x = rep(xs, 3), y = c(dens(xs, a1, b1), dens(xs, k + 1, if (tasso) n else n - k + 1),
                                          if (propria) dens(xs, a0, b0) else rep(NA, length(xs))),
                    curva = factor(rep(c("A posteriori", "Verosimiglianza normalizzata", "A priori"), each = length(xs)),
                                   c("A priori", "Verosimiglianza normalizzata", "A posteriori")))
ytop <- 1.1 * max(curve$y[curve$x >= 0.03 * xmax], na.rm = TRUE)
area <- data.frame(x = xs[xs >= lim[1] & xs <= lim[2]])
area$y <- dens(area$x, a1, b1)
g1 <- ggplot(curve[!is.na(curve$y), ], aes(x, y, colour = curva)) +
  geom_area(data = area, aes(x, y), inherit.aes = FALSE, fill = "#122D3B", alpha = 0.15)
if (p$metodo == "metropolis") g1 <- g1 + geom_histogram(data = data.frame(x = th), aes(x, after_stat(density)),
                                                        inherit.aes = FALSE, bins = 60, fill = col_geo[3], alpha = 0.35)
g1 <- g1 + geom_line(linewidth = 1.05) + coord_cartesian(ylim = c(0, ytop)) +
  scale_colour_manual(values = c("A priori" = col_geo[1], "Verosimiglianza normalizzata" = col_geo[2],
                                 "A posteriori" = "#122D3B"), drop = FALSE) +
  labs(title = "Dalla distribuzione a priori a quella a posteriori",
       subtitle = paste0("Distribuzione a priori ", c(uniforme = "uniforme", jeffreys = "di Jeffreys",
                                                      analoghi = "dalle unità analoghe")[[p$priori]],
                         if (!propria) ", impropria e non disegnata" else "", " · ",
                         c(coniugata = "forma chiusa", griglia = "griglia", metropolis = "Metropolis")[[p$metodo]],
                         " · area: intervallo al 95%"),
       x = "Frazione di alberi con cicatrici", y = "Densità", colour = NULL)
ints <- function(y, nn) if (tasso) qgamma(c(0.025, 0.975), y + 0.5, nn) else qbeta(c(0.025, 0.975), y + 0.5, nn - y + 0.5)
fo <- data.frame(unita = an$bosco, stima = r, t(sapply(seq_len(nrow(an)), function(i) ints(an$alberi_con_cicatrici[i], an$alberi_campionati[i]))),
                 tipo = "Unità analoghe")
names(fo)[3:4] <- c("inf", "sup")
fo <- fo[order(fo$stima), ]
fo <- rbind(fo, data.frame(unita = "Unità locale: dati", stima = k / n, inf = ints(k, n)[1], sup = ints(k, n)[2],
                           tipo = "Dati locali"),
            data.frame(unita = "Unità locale: a posteriori", stima = media, inf = lim[1], sup = lim[2], tipo = "A posteriori"))
fo$unita <- factor(fo$unita, fo$unita)
g2 <- ggplot(fo, aes(stima, unita, colour = tipo))
if (propria) g2 <- g2 + annotate("rect", xmin = qq(0.025, a0, b0), xmax = qq(0.975, a0, b0), ymin = -Inf, ymax = Inf,
                                 fill = col_geo[1], alpha = 0.12)
g2 <- g2 + geom_errorbar(aes(xmin = inf, xmax = sup), width = 0, orientation = "y") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("Unità analoghe" = col_geo[6], "Dati locali" = col_geo[2], "A posteriori" = "#122D3B")) +
  labs(title = "Unità analoghe e unità locale",
       subtitle = paste("Intervalli di Jeffreys al 95%", if (propria) "· fascia: 95% a priori" else ""),
       x = "Frazione di alberi con cicatrici", y = NULL, colour = NULL)
pr <- data.frame(j = rep(0:jmax, 2), prob = c(pf, pf_puntuale),
                 tipo = factor(rep(c("Predittiva a posteriori", "Stima puntuale"), each = jmax + 1),
                               c("Predittiva a posteriori", "Stima puntuale")))
pr <- pr[pr$j <= max(1, which(cumsum(pf) >= 0.995)[1] - 1, which(cumsum(pf_puntuale) >= 0.995)[1] - 1), ]
g3 <- ggplot(pr, aes(j, prob, fill = tipo)) + geom_col(position = position_dodge(width = 0.8), width = 0.75) +
  scale_fill_manual(values = c("Predittiva a posteriori" = "#122D3B", "Stima puntuale" = col_geo[2])) +
  scale_x_continuous(breaks = function(l) unique(round(pretty(l)))) +
  labs(title = "Eventi attesi in 5 nuovi alberi", subtitle = "Probabilità di ciascun numero di eventi",
       x = "Alberi con cicatrici fra 5 nuovi alberi", y = "Probabilità", fill = NULL)
plots <- list(g1, g2, g3)
