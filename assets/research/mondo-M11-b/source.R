# Parcelle di inventario forestale: coordinate est_km e nord_km in km e valore biomassa_Mgha. Con la tendenza rimossa l'analisi usa i
# residui di una regressione lineare sulle coordinate; nelle previsioni la tendenza viene aggiunta di nuovo.
d <- data.frame(x = observations$est_km, y = observations$nord_km, z = observations$biomassa_Mgha)
stopifnot(!anyNA(d), !any(duplicated(d[, c("x", "y")])))
n <- nrow(d)
piano <- lm(z ~ x + y, data = d)
d$r <- if (p$tendenza == "rimossa") residuals(piano) else d$z - mean(d$z)
D <- as.matrix(dist(d[, c("x", "y")]))

# Indice di Moran con pesi binari verso i k siti più vicini, resi simmetrici. Il test di permutazione
# rimescola i valori sui siti con la geometria fissa: 499 permutazioni danno la distribuzione di riferimento.
W <- t(apply(D, 1, function(riga) replace(numeric(n), order(riga)[2:(p$k + 1)], 1)))
W <- pmax(W, t(W))
moran <- function(v) { v <- v - mean(v); n / sum(W) * sum(W * outer(v, v)) / sum(v^2) }
I <- moran(d$r)
permutati <- replicate(499, moran(sample(d$r)))
p_moran <- (1 + sum(permutati >= I)) / 500

# Semivariogramma empirico: semidifferenze quadratiche delle coppie raggruppate in 12 classi di distanza fino
# a metà della distanza massima. Modello esponenziale con pepita, contributo e range pratico, stimato ai minimi
# quadrati pesati per il numero di coppie di ogni classe; parscale porta i tre parametri su scale confrontabili.
coppie <- which(upper.tri(D), arr.ind = TRUE)
h <- D[coppie]
g <- 0.5 * (d$r[coppie[, 1]] - d$r[coppie[, 2]])^2
limite <- max(h) / 2
classe <- cut(h, seq(0, limite, length.out = 13))
vario <- data.frame(h = tapply(h, classe, mean), gamma = tapply(g, classe, mean),
                    coppie = as.vector(table(classe)))
vario <- vario[vario$coppie > 0, ]
esponenziale <- function(q, h) q[1] + q[2] * (1 - exp(-3 * h / q[3]))
scarto <- function(q) sum(vario$coppie * (vario$gamma - esponenziale(q, vario$h))^2)
alto <- max(vario$gamma)
fit <- optim(c(min(vario$gamma) / 2, alto / 2, limite / 2), scarto, method = "L-BFGS-B",
             lower = c(0, alto * 1e-6, limite / 50), upper = c(alto, 3 * alto, 3 * limite),
             control = list(parscale = c(alto, alto, limite)))
pepita <- fit$par[1]
soglia <- fit$par[1] + fit$par[2]

# Validazione: si escludono a turno un sito oppure un blocco di una griglia 4 x 4, si prevedono i siti
# esclusi con IDW di esponente p dai siti rimasti e si confronta l'errore con quello della loro media.
gruppo <- if (p$validazione == "singola") seq_len(n) else
  interaction(cut(d$x, 4), cut(d$y, 4), drop = TRUE)
prevedi <- function(dentro, nuovi) {
  base <- if (p$tendenza == "rimossa") lm(z ~ x + y, data = dentro) else NULL
  res <- if (is.null(base)) dentro$z else residuals(base)
  tend <- if (is.null(base)) 0 else predict(base, nuovi)
  tend + idw(as.matrix(dentro[, c("x", "y")]), res, as.matrix(nuovi[, c("x", "y")]), p$potenza)
}
prev <- media <- numeric(n)
for (b in unique(gruppo)) {
  fuori <- gruppo == b
  prev[fuori] <- prevedi(d[!fuori, ], d[fuori, ])
  media[fuori] <- mean(d$z[!fuori])
}
rmse <- function(e) sqrt(mean(e^2))
metrics <- metric(
  "Siti" = n,
  "Indice di Moran" = f(I),
  "p del test di permutazione" = f(p_moran, 2),
  "Pepita [(Mg/ha)²]" = f(pepita),
  "Soglia [(Mg/ha)²]" = f(soglia),
  "Quota della pepita [%]" = f(100 * pepita / soglia),
  "Range pratico [km]" = f(fit$par[3]),
  "Gruppi di validazione" = length(unique(gruppo)),
  "RMSE di IDW [Mg/ha]" = f(rmse(prev - d$z)),
  "RMSE della media [Mg/ha]" = f(rmse(media - d$z)),
  "Rapporto fra i due RMSE" = f(rmse(prev - d$z) / rmse(media - d$z))
)
data <- data.frame(sito = observations$sito, x = d$x, y = d$y, valore = d$z, previsione = signif(prev, 4),
                   media = signif(media, 4), gruppo = as.integer(factor(gruppo)))

# Carta della previsione IDW con tutti i siti; semivariogramma con il modello; valori osservati contro
# previsioni della validazione.
griglia <- expand.grid(x = seq(min(d$x), max(d$x), length.out = 60),
                       y = seq(min(d$y), max(d$y), length.out = 60))
griglia$z <- prevedi(d, griglia)
g1 <- ggplot(griglia, aes(x, y, fill = z)) + geom_raster() + coord_equal() +
  geom_point(data = d, aes(x, y), inherit.aes = FALSE, shape = 21, fill = NA, colour = "#122D3B", size = 1.6) +
  scale_fill_gradientn(colours = c("#153F56", "#298C9C", "#B8CDB2", "#F1D889", "#AD542F"), name = NULL) +
  labs(title = "Biomassa epigea prevista con IDW", subtitle = paste("IDW con esponente", p$potenza, "· tendenza", p$tendenza),
       x = "Est [km]", y = "Nord [km]") +
  theme(legend.position = "right", legend.key.height = unit(1.4, "cm"))
curva <- data.frame(h = seq(0, limite, length.out = 200))
curva$gamma <- esponenziale(fit$par, curva$h)
g2 <- ggplot(vario, aes(h, gamma)) +
  geom_hline(yintercept = c(pepita, soglia), linetype = "dashed", colour = "grey55") +
  geom_line(data = curva, colour = col_geo[2], linewidth = 1) +
  geom_point(aes(size = coppie), colour = col_geo[1], alpha = 0.85) +
  scale_size_area(max_size = 5, guide = "none") +
  labs(title = "Semivariogramma empirico e modello",
       subtitle = "Tratteggio: pepita e soglia; punti proporzionali alle coppie",
       x = "Distanza [km]", y = "Semivarianza [(Mg/ha)²]")
g3 <- ggplot(data.frame(osservato = d$z, previsto = prev), aes(previsto, osservato)) +
  geom_abline(slope = 1, intercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2, alpha = 0.8) +
  labs(title = "Validazione di IDW",
       subtitle = if (p$validazione == "singola") "Esclusione di un sito alla volta" else "Esclusione di un blocco alla volta",
       x = "Previsto [Mg/ha]", y = "Osservato [Mg/ha]")
plots <- list(g1, g2, g3)
