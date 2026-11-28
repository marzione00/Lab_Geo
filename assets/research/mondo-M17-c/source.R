# Analisi degli ossidi maggiori: ogni riga è una composizione in percentuale in peso; un valore negativo indica una misura sotto il limite
# di rivelabilità, pari al suo valore assoluto. La sottocomposizione esclude SiO2.
d <- observations
tutte <- c("SiO2", "Al2O3", "FeO", "MgO", "CaO", "Na2O", "K2O")
parti <- if (p$composizione == "sottocomposizione") setdiff(tutte, "SiO2") else tutte
stopifnot(all(c("gruppo", tutte) %in% names(d)), !anyNA(d[tutte]), all(d[tutte] != 0),
          all(d$gruppo %in% c("toleiitica", "calcalcalina")))
chiudi <- function(cols) {
  M <- as.matrix(d[cols])
  M[M < 0] <- p$fattore * abs(M[M < 0])
  M / rowSums(M)
}
X <- chiudi(parti)
sotto <- rowSums(d[parti] < 0)

# Associazioni entro il gruppo toleiitica: correlazioni fra percentuali nella composizione completa e nella
# sottocomposizione, varianze dei log-rapporti, che dipendono soltanto dalle due parti confrontate.
uno <- d$gruppo == "toleiitica"
Xc <- chiudi(tutte)[uno, ]
Xs <- chiudi(setdiff(tutte, "SiO2"))[uno, ]
coppie <- combn(setdiff(tutte, "SiO2"), 2)
r_c <- apply(coppie, 2, function(k) cor(Xc[, k[1]], Xc[, k[2]]))
r_s <- apply(coppie, 2, function(k) cor(Xs[, k[1]], Xs[, k[2]]))
r_x <- apply(combn(parti, 2), 2, function(k) cor(X[uno, k[1]], X[uno, k[2]]))
vlr <- function(Y) var(log(Y[, "FeO"] / Y[, "CaO"]))

# Centri dei gruppi, aritmetico oppure geometrico richiuso, e bilancio alcali contro ferro e magnesio: logaritmo del rapporto fra
# le medie geometriche dei due gruppi di parti, con il fattore che lo rende una coordinata ortonormale.
centro <- function(Y) {
  if (p$centro == "aritmetico") return(colMeans(Y))
  g <- exp(colMeans(log(Y)))
  g / sum(g)
}
C1 <- centro(X[d$gruppo == "toleiitica", , drop = FALSE])
C2 <- centro(X[d$gruppo == "calcalcalina", , drop = FALSE])
num <- intersect(c("Na2O", "K2O"), parti)
den <- intersect(c("FeO", "MgO"), parti)
L <- log(X)
bil <- sqrt(length(num) * length(den) / (length(num) + length(den))) *
  (rowMeans(L[, num, drop = FALSE]) - rowMeans(L[, den, drop = FALSE]))
tt <- t.test(bil[d$gruppo == "calcalcalina"], bil[d$gruppo == "toleiitica"])
metrics <- metric(
  "Campioni" = nrow(d),
  "Parti analizzate" = length(parti),
  "Valori sotto il limite" = sum(sotto),
  "Correlazioni negative fra le coppie [%]" = f(100 * mean(r_x < 0)),
  "Correlazione fra FeO e CaO" = f(cor(X[uno, "FeO"], X[uno, "CaO"]), 2),
  "Correlazione fra FeO e CaO nella composizione completa" = f(cor(Xc[, "FeO"], Xc[, "CaO"]), 2),
  "Correlazione fra FeO e CaO nella sottocomposizione" = f(cor(Xs[, "FeO"], Xs[, "CaO"]), 2),
  "Varianza di ln(FeO/CaO) nella composizione completa" = f(vlr(Xc)),
  "Varianza di ln(FeO/CaO) nella sottocomposizione" = f(vlr(Xs)),
  "FeO nel centro di toleiitica [%]" = f(100 * C1[["FeO"]]),
  "FeO nel centro di calcalcalina [%]" = f(100 * C2[["FeO"]]),
  "Bilancio medio in toleiitica" = f(mean(bil[d$gruppo == "toleiitica"])),
  "Bilancio medio in calcalcalina" = f(mean(bil[d$gruppo == "calcalcalina"])),
  "Differenza di bilancio calcalcalina meno toleiitica" = f(tt$estimate[[1]] - tt$estimate[[2]]),
  "Limite inferiore al 95%" = f(tt$conf.int[1]),
  "Limite superiore al 95%" = f(tt$conf.int[2])
)
data <- data.frame(campione = d$campione, gruppo = factor(d$gruppo, c("toleiitica", "calcalcalina")),
                   bilancio = round(bil, 4), sotto_limite = sotto)

# Diagramma ternario di A (Na2O + K2O), M (MgO) e F (FeO) con i centri dei gruppi; correlazioni fra le stesse coppie
# nella composizione completa e nella sottocomposizione; bilancio per gruppo.
ternario <- function(Y) {
  Y <- as.data.frame(Y)
  T <- cbind(with(Y, Na2O + K2O), with(Y, MgO), with(Y, FeO))
  T <- T / rowSums(T)
  data.frame(x = T[, 2] + T[, 3] / 2, y = T[, 3] * sqrt(3) / 2)
}
pt <- cbind(ternario(X), gruppo = factor(d$gruppo, c("toleiitica", "calcalcalina")))
ct <- cbind(ternario(rbind(C1, C2)), gruppo = factor(c("toleiitica", "calcalcalina"), c("toleiitica", "calcalcalina")))
bordo <- data.frame(x = c(0, 1, 0.5, 0), y = c(0, 0, sqrt(3) / 2, 0))
vertici <- data.frame(x = c(-0.04, 1.04, 0.5), y = c(-0.05, -0.05, sqrt(3) / 2 + 0.05),
                      lab = c("A (Na2O + K2O)", "M (MgO)", "F (FeO)"))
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
                  composizione = rep(c("Completa", "Senza SiO2"), each = ncol(coppie)))
g2 <- ggplot(cop, aes(r, reorder(coppia, r), colour = composizione)) +
  geom_vline(xintercept = 0, colour = "grey60") +
  geom_line(aes(group = coppia), colour = "grey70") + geom_point(size = 2.6) +
  scale_colour_manual(values = col_geo[1:2]) +
  labs(title = "Correlazioni fra percentuali",
       subtitle = "Gruppo toleiitica · stesse coppie, due chiusure diverse", x = "Correlazione", y = NULL)
g3 <- ggplot(data, aes(gruppo, bilancio, colour = gruppo)) + geom_boxplot(outlier.shape = NA, width = 0.5) +
  geom_jitter(aes(shape = sotto_limite > 0), width = 0.15, size = 2, alpha = 0.7) +
  scale_colour_manual(values = col_geo[1:2], guide = "none") +
  scale_shape_manual(values = c("FALSE" = 16, "TRUE" = 4),
                     labels = c("Tutte misurate", "Con valori sostituiti")) +
  labs(title = "Bilancio alcali contro ferro e magnesio",
       subtitle = paste("Valori sotto il limite sostituiti con", format(p$fattore, decimal.mark = ","),
                        "volte il limite"), x = NULL, y = "Bilancio")
plots <- list(g1, g2, g3)
