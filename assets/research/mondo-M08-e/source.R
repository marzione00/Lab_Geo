# Bacini idrografici: la colonna classe (substrato del bacino letto sulla carta geologica) resta fuori dall'analisi e serve soltanto al
# confronto finale. Nella preparazione logaritmica le variabili positive e asimmetriche passano ai log10.
v <- if (p$variabili == "tutte") c("area_km2", "lunghezza_km", "rilievo_m", "densita_drenaggio", "frequenza_aste", "integrale_ipsometrico", "circolarita") else c("densita_drenaggio", "frequenza_aste", "integrale_ipsometrico", "circolarita")
logv <- intersect(v, c("area_km2", "lunghezza_km", "rilievo_m", "densita_drenaggio", "frequenza_aste"))
X <- as.matrix(observations[, v])
stopifnot(!anyNA(X), all(X[, logv] > 0))
if (p$trasformazione == "log") X[, logv] <- log10(X[, logv])
Z <- scale(X, center = TRUE, scale = p$trasformazione != "originali")

# Componenti principali della matrice preparata. Il segno di ogni componente è arbitrario: lo si fissa
# in modo che la variabile con il peso maggiore in valore assoluto abbia peso positivo.
pca <- prcomp(Z, center = FALSE, scale. = FALSE)
segno <- apply(pca$rotation, 2, function(r) sign(r[which.max(abs(r))]))
pca$rotation <- sweep(pca$rotation, 2, segno, `*`)
pca$x <- sweep(pca$x, 2, segno, `*`)
quota <- 100 * pca$sdev^2 / sum(pca$sdev^2)
principale <- function(j) rownames(pca$rotation)[which.max(abs(pca$rotation[, j]))]

# Gruppi nello spazio completo della matrice preparata: k-medie con 25 partenze oppure legame di Ward.
gruppo <- if (p$metodo == "kmedie") kmeans(Z, centers = p$k, nstart = 25)$cluster else
  cutree(hclust(dist(Z), method = "ward.D2"), k = p$k)
gruppo <- rank(tapply(pca$x[, 1], gruppo, mean))[gruppo]

# Silhouette: per ogni campione confronta la distanza media dal proprio gruppo (a) con quella dal gruppo
# vicino più prossimo (b). L'indice di Rand corretto misura l'accordo con la classe di campo.
D <- as.matrix(dist(Z))
sil <- sapply(seq_len(nrow(Z)), function(i) {
  propri <- gruppo == gruppo[i] & seq_len(nrow(Z)) != i
  if (!any(propri)) return(0)
  a <- mean(D[i, propri])
  b <- min(tapply(D[i, gruppo != gruppo[i]], gruppo[gruppo != gruppo[i]], mean))
  (b - a) / max(a, b)
})
coppie <- function(x) sum(x * (x - 1) / 2)
tab <- table(observations$classe, gruppo)
attese <- coppie(rowSums(tab)) * coppie(colSums(tab)) / coppie(nrow(Z))
ari <- (coppie(tab) - attese) / ((coppie(rowSums(tab)) + coppie(colSums(tab))) / 2 - attese)

# Risultati: quota di varianza delle componenti, variabili dominanti, gruppi e accordo con le classi.
nomi <- c(log = "logaritmi standardizzati", standard = "valori standardizzati",
          originali = "valori originali centrati")
metrics <- metric(
  "Campioni" = nrow(Z),
  "Variabili usate" = ncol(Z),
  "Trasformazione" = nomi[[p$trasformazione]],
  "Varianza di PC1 [%]" = f(quota[1]),
  "Varianza di PC1 e PC2 [%]" = f(sum(quota[1:2])),
  "Componenti per l’80% della varianza" = which(cumsum(quota) >= 80)[1],
  "Variabile principale di PC1" = principale(1),
  "Peso della variabile principale di PC1" = f(max(abs(pca$rotation[, 1]))),
  "Variabile principale di PC2" = principale(2),
  "Metodo di raggruppamento" = c(kmedie = "k-medie", ward = "legame di Ward")[[p$metodo]],
  "Numerosità dei gruppi" = paste(as.vector(table(gruppo)), collapse = ", "),
  "Silhouette media" = f(mean(sil)),
  "Indice di Rand corretto" = f(ari)
)
data <- data.frame(campione = observations$campione, classe = observations$classe, PC1 = round(pca$x[, 1], 3),
                   PC2 = round(pca$x[, 2], 3), gruppo = gruppo, silhouette = round(sil, 3))

# Piano delle prime due componenti con le direzioni delle variabili; tabella fra classi e gruppi;
# profilo dei gruppi come media standardizzata di ciascuna variabile.
sc <- data.frame(pca$x[, 1:2], gruppo = factor(gruppo), classe = observations$classe)
lunghezza <- 0.9 * max(abs(pca$x[, 1:2]))
frecce <- data.frame(var = rownames(pca$rotation), x = lunghezza * pca$rotation[, 1],
                     y = lunghezza * pca$rotation[, 2])
# Etichette sfalsate in verticale quando si sovrapporrebbero: la larghezza stimata dipende dal numero
# di caratteri del nome.
frecce$lx <- 1.15 * frecce$x
frecce$ly <- 1.15 * frecce$y
passo <- 0.08 * diff(range(c(pca$x[, 2], frecce$ly)))
carattere <- 0.011 * diff(range(c(pca$x[, 1], frecce$lx)))
for (i in seq_len(nrow(frecce))[-1]) {
  prima <- seq_len(i - 1)
  larghe <- abs(frecce$lx[prima] - frecce$lx[i]) <
    carattere * (nchar(frecce$var[prima]) + nchar(frecce$var[i])) / 2
  while (any(larghe & abs(frecce$ly[prima] - frecce$ly[i]) < passo)) frecce$ly[i] <- frecce$ly[i] - passo
}
g1 <- ggplot(sc, aes(PC1, PC2)) +
  geom_hline(yintercept = 0, colour = "grey75") + geom_vline(xintercept = 0, colour = "grey75") +
  geom_point(aes(colour = gruppo, shape = classe), size = 2.6, alpha = 0.85) +
  geom_segment(data = frecce, aes(x = 0, y = 0, xend = x, yend = y), inherit.aes = FALSE,
               arrow = arrow(length = unit(0.18, "cm")), colour = "#273E4A") +
  geom_label(data = frecce, aes(x = lx, y = ly, label = var), inherit.aes = FALSE,
             size = 4.3, label.size = 0, fill = "#F5F6F3", alpha = 0.8) +
  scale_colour_manual(values = col_geo) +
  labs(title = "Bacini idrografici nel piano delle componenti",
       subtitle = sprintf("PC1 %.0f%% e PC2 %.0f%% della varianza · colore: gruppo, forma: classe",
                          quota[1], quota[2]),
       x = sprintf("PC1 (%.0f%%)", quota[1]), y = sprintf("PC2 (%.0f%%)", quota[2])) +
  guides(colour = guide_legend(nrow = 1), shape = guide_legend(nrow = 2))
ct <- as.data.frame(tab)
names(ct) <- c("classe", "gruppo", "n")
g2 <- ggplot(ct, aes(gruppo, classe, fill = n)) + geom_tile(colour = "#F5F6F3", linewidth = 1) +
  geom_text(aes(label = n), size = 5.5, colour = ifelse(ct$n > max(ct$n) / 2, "white", "#122D3B")) +
  scale_fill_gradient(low = "#E3ECEA", high = col_geo[1], limits = c(0, max(ct$n)), guide = "none") +
  labs(title = "Classi di campo e gruppi", subtitle = paste("Indice di Rand corretto", f(ari, 2)),
       x = "Gruppo", y = NULL)
prof <- aggregate(as.data.frame(scale(X)), list(gruppo = gruppo), mean)
prof <- data.frame(gruppo = factor(rep(prof$gruppo, ncol(X))),
                   variabile = factor(rep(colnames(X), each = nrow(prof)), levels = rev(colnames(X))),
                   media = unlist(prof[, -1], use.names = FALSE))
g3 <- ggplot(prof, aes(gruppo, variabile, fill = media)) + geom_tile(colour = "#F5F6F3", linewidth = 1) +
  geom_text(aes(label = sprintf("%.1f", round(media, 1) + 0)), size = 4.6) +
  scale_fill_gradient2(low = col_geo[1], mid = "#F5F6F3", high = col_geo[2], midpoint = 0, guide = "none") +
  labs(title = "Profilo dei gruppi", subtitle = "Media standardizzata di ogni variabile",
       x = "Gruppo", y = NULL)
plots <- list(g1, g2, g3)
