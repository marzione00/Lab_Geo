# Misure di rimbalzo dello sclerometro in due gruppi, fresco e alterato; i punti misurati sui due tipi di granito sono indipendenti.
appaiato <- FALSE
d <- observations[order(observations$campione), ]
A_tutte <- d$rimbalzo[d$granito == "fresco"]
B_tutte <- d$rimbalzo[d$granito == "alterato"]
n <- min(p$n, length(A_tutte), length(B_tutte))
A <- A_tutte[seq_len(n)]
B <- B_tutte[seq_len(n)]
stopifnot(n >= 5)
direzione <- if (p$alternativa == "bilaterale") "two.sided" else "less"
diff_oss <- mean(B) - mean(A)

# Test scelto sulla differenza alterato meno fresco. La distribuzione di permutazione scambia a caso le
# etichette dei gruppi, oppure il segno delle differenze nelle coppie, e serve sia al test di
# permutazione sia al grafico della distribuzione sotto l'ipotesi nulla.
nulla <- replicate(2000, if (appaiato) mean((B - A) * sample(c(-1, 1), n, replace = TRUE)) else {
  z <- sample(c(A, B))
  mean(z[seq_len(n)]) - mean(z[-seq_len(n)])
})
p_perm <- switch(direzione,
  two.sided = (sum(abs(nulla) >= abs(diff_oss)) + 1) / 2001,
  greater = (sum(nulla >= diff_oss) + 1) / 2001,
  less = (sum(nulla <= diff_oss) + 1) / 2001)
risultato <- switch(p$test,
  welch = { t <- t.test(B, A, paired = appaiato, alternative = direzione); c(unname(t$statistic), t$p.value) },
  wilcoxon = { w <- wilcox.test(B, A, paired = appaiato, alternative = direzione, exact = FALSE); c(unname(w$statistic), w$p.value) },
  permutazione = c(diff_oss, p_perm))
ic <- t.test(B, A, paired = appaiato)$conf.int
effetto <- if (appaiato) mean(B - A) / sd(B - A) else diff_oss / sqrt((var(A) + var(B)) / 2)

# Potenza: 300 nuovi campioni di n misure per gruppo, estratti con reinserimento da tutte le misure
# disponibili, e quota di quelli in cui il test t rifiuta l'ipotesi nulla al livello 0,05.
rifiuti <- replicate(300, {
  i <- sample(length(A_tutte), n, replace = TRUE)
  j <- if (appaiato) i else sample(length(B_tutte), n, replace = TRUE)
  t.test(B_tutte[j], A_tutte[i], paired = appaiato, alternative = direzione)$p.value < 0.05
})
metrics <- metric(
  "Punti per gruppo" = n,
  "Media fresco [R]" = f(mean(A), 4),
  "Media alterato [R]" = f(mean(B), 4),
  "Differenza delle medie [R]" = f(diff_oss, 3),
  "Intervallo al 95%, limite inferiore [R]" = f(ic[1], 3),
  "Intervallo al 95%, limite superiore [R]" = f(ic[2], 3),
  "Statistica del test" = f(risultato[1], 4),
  "Valore p" = format(risultato[2], digits = 3),
  "Dimensione dell’effetto" = f(effetto, 3),
  "Potenza stimata del test t" = f(mean(rifiuti), 3)
)
data <- data.frame(indice = seq_len(n), A = A, B = B)
names(data)[2:3] <- c("fresco", "alterato")

# Misure dei due gruppi, con le coppie unite da segmenti nel disegno appaiato, e distribuzione
# della differenza delle medie sotto l'ipotesi nulla, con il valore osservato.
lungo <- data.frame(gruppo = factor(rep(c("fresco", "alterato"), each = n), levels = c("fresco", "alterato")),
                    valore = c(A, B), coppia = rep(seq_len(n), 2))
g1 <- ggplot(lungo, aes(x = gruppo, y = valore)) +
  geom_boxplot(fill = col_geo[1], alpha = 0.25, outlier.shape = NA, width = 0.5)
if (appaiato) g1 <- g1 + geom_line(aes(group = coppia), colour = "grey60", alpha = 0.6)
g1 <- g1 + geom_point(aes(colour = gruppo), size = 2, alpha = 0.8,
                      position = if (appaiato) "identity" else position_jitter(width = 0.08, height = 0)) +
  scale_colour_manual(values = col_geo[c(2, 3)], guide = "none") +
  labs(title = "Rimbalzo dello sclerometro sul granito", subtitle = paste(n, if (appaiato) "coppie" else "misure per gruppo", "· test", p$test),
       x = NULL, y = "Numero di rimbalzo R")
g2 <- ggplot(data.frame(x = nulla), aes(x = x)) +
  geom_histogram(bins = 40, fill = col_geo[1], alpha = 0.7) +
  geom_vline(xintercept = diff_oss, colour = col_geo[2], linewidth = 1.2) +
  labs(title = "Distribuzione di permutazione", subtitle = "Differenza delle medie sotto l’ipotesi nulla; linea: valore osservato",
       x = "Differenza alterato meno fresco [R]", y = "Permutazioni")
plots <- list(g1, g2)
