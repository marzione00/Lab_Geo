# Analisi granulometriche: ogni riga è una composizione in percentuale in peso; un valore negativo indica una misura sotto il limite
# di rivelabilità, pari al suo valore assoluto. La sottocomposizione esclude ghiaia.
d <- observations
tutte <- c("ghiaia", "sabbia", "limo", "argilla")
parti <- if (p$composizione == "sottocomposizione") setdiff(tutte, "ghiaia") else tutte
stopifnot(all(c("gruppo", tutte) %in% names(d)), !anyNA(d[tutte]), all(d[tutte] != 0),
          all(d$gruppo %in% c("till", "glaciolacustre")))
chiudi <- function(cols) {
  M <- as.matrix(d[cols])
  M[M < 0] <- p$fattore * abs(M[M < 0])
  M / rowSums(M)
}
X <- chiudi(parti)
sotto <- rowSums(d[parti] < 0)

# Associazioni entro il gruppo till: correlazioni fra percentuali nella composizione completa e nella
# sottocomposizione, varianze dei log-rapporti, che dipendono soltanto dalle due parti confrontate.
uno <- d$gruppo == "till"
Xc <- chiudi(tutte)[uno, ]
Xs <- chiudi(setdiff(tutte, "ghiaia"))[uno, ]
coppie <- combn(setdiff(tutte, "ghiaia"), 2)
r_c <- apply(coppie, 2, function(k) cor(Xc[, k[1]], Xc[, k[2]]))
r_s <- apply(coppie, 2, function(k) cor(Xs[, k[1]], Xs[, k[2]]))
r_x <- apply(combn(parti, 2), 2, function(k) cor(X[uno, k[1]], X[uno, k[2]]))
vlr <- function(Y) var(log(Y[, "sabbia"] / Y[, "limo"]))

# Centri dei gruppi, aritmetico oppure geometrico richiuso, e bilancio fini contro grossolani: logaritmo del rapporto fra
# le medie geometriche dei due gruppi di parti, con il fattore che lo rende una coordinata ortonormale.
centro <- function(Y) {
  if (p$centro == "aritmetico") return(colMeans(Y))
  g <- exp(colMeans(log(Y)))
  g / sum(g)
}
C1 <- centro(X[d$gruppo == "till", , drop = FALSE])
C2 <- centro(X[d$gruppo == "glaciolacustre", , drop = FALSE])
num <- intersect(c("limo", "argilla"), parti)
den <- intersect(c("ghiaia", "sabbia"), parti)
L <- log(X)
bil <- sqrt(length(num) * length(den) / (length(num) + length(den))) *
  (rowMeans(L[, num, drop = FALSE]) - rowMeans(L[, den, drop = FALSE]))
tt <- t.test(bil[d$gruppo == "glaciolacustre"], bil[d$gruppo == "till"])
metrics <- metric(
  "Campioni" = nrow(d),
  "Parti analizzate" = length(parti),
  "Valori sotto il limite" = sum(sotto),
  "Correlazioni negative fra le coppie [%]" = f(100 * mean(r_x < 0)),
  "Correlazione fra sabbia e limo" = f(cor(X[uno, "sabbia"], X[uno, "limo"]), 2),
  "Correlazione fra sabbia e limo nella composizione completa" = f(cor(Xc[, "sabbia"], Xc[, "limo"]), 2),
  "Correlazione fra sabbia e limo nella sottocomposizione" = f(cor(Xs[, "sabbia"], Xs[, "limo"]), 2),
  "Varianza di ln(sabbia/limo) nella composizione completa" = f(vlr(Xc)),
  "Varianza di ln(sabbia/limo) nella sottocomposizione" = f(vlr(Xs)),
  "sabbia nel centro di till [%]" = f(100 * C1[["sabbia"]]),
  "sabbia nel centro di glaciolacustre [%]" = f(100 * C2[["sabbia"]]),
  "Bilancio medio in till" = f(mean(bil[d$gruppo == "till"])),
  "Bilancio medio in glaciolacustre" = f(mean(bil[d$gruppo == "glaciolacustre"])),
  "Differenza di bilancio glaciolacustre meno till" = f(tt$estimate[[1]] - tt$estimate[[2]]),
  "Limite inferiore al 95%" = f(tt$conf.int[1]),
  "Limite superiore al 95%" = f(tt$conf.int[2])
)
data <- data.frame(campione = d$campione, gruppo = factor(d$gruppo, c("till", "glaciolacustre")),
                   bilancio = round(bil, 4), sotto_limite = sotto)

# Diagramma ternario di Sabbia, Limo e Argilla con i centri dei gruppi; correlazioni fra le stesse coppie
# nella composizione completa e nella sottocomposizione; bilancio per gruppo.
ternario <- function(Y) {
  Y <- as.data.frame(Y)
  T <- cbind(with(Y, sabbia), with(Y, limo), with(Y, argilla))
  T <- T / rowSums(T)
  data.frame(x = T[, 2] + T[, 3] / 2, y = T[, 3] * sqrt(3) / 2)
}
pt <- cbind(ternario(X), gruppo = factor(d$gruppo, c("till", "glaciolacustre")))
ct <- cbind(ternario(rbind(C1, C2)), gruppo = factor(c("till", "glaciolacustre"), c("till", "glaciolacustre")))
bordo <- data.frame(x = c(0, 1, 0.5, 0), y = c(0, 0, sqrt(3) / 2, 0))
vertici <- data.frame(x = c(-0.04, 1.04, 0.5), y = c(-0.05, -0.05, sqrt(3) / 2 + 0.05),
                      lab = c("Sabbia", "Limo", "Argilla"))
g1 <- ggplot(pt, aes(x, y, colour = gruppo)) +
  geom_path(data = bordo, aes(x, y), colour = "grey50", inherit.aes = FALSE) +
  geom_point(alpha = 0.6, size = 1.8) +
  geom_point(data = ct, shape = 23, size = 5, fill = "white", stroke = 1.5) +
  geom_text(data = vertici, aes(x, y, label = lab), inherit.aes = FALSE, size = 5) +
  scale_colour_manual(values = col_geo[1:2]) + coord_equal(xlim = c(-0.2, 1.2), clip = "off") +
  theme(axis.text = element_blank(), axis.title = element_blank(), panel.grid.major = element_blank()) +
  labs(title = "Diagramma ternario",
       subtitle = paste("Rombi: centri", if (p$centro == "aritmetico") "aritmetici" else "geometrici",
                        "dei gruppi"))
cop <- data.frame(coppia = rep(apply(coppie, 2, paste, collapse = "–"), 2), r = c(r_c, r_s),
                  composizione = rep(c("Completa", "Senza ghiaia"), each = ncol(coppie)))
g2 <- ggplot(cop, aes(r, reorder(coppia, r), colour = composizione)) +
  geom_vline(xintercept = 0, colour = "grey60") +
  geom_line(aes(group = coppia), colour = "grey70") + geom_point(size = 2.6) +
  scale_colour_manual(values = col_geo[1:2]) +
  labs(title = "Correlazioni fra percentuali",
       subtitle = "Gruppo till · stesse coppie, due chiusure diverse", x = "Correlazione", y = NULL)
g3 <- ggplot(data, aes(gruppo, bilancio, colour = gruppo)) + geom_boxplot(outlier.shape = NA, width = 0.5) +
  geom_jitter(aes(shape = sotto_limite > 0), width = 0.15, size = 2, alpha = 0.7) +
  scale_colour_manual(values = col_geo[1:2], guide = "none") +
  scale_shape_manual(values = c("FALSE" = 16, "TRUE" = 4),
                     labels = c("Tutte misurate", "Con valori sostituiti")) +
  labs(title = "Bilancio fini contro grossolani",
       subtitle = paste("Valori sotto il limite sostituiti con", format(p$fattore, decimal.mark = ","),
                        "volte il limite"), x = NULL, y = "Bilancio")
plots <- list(g1, g2, g3)
