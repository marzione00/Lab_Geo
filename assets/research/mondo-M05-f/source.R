# Le prime n misure del registro, raccolte in ordine casuale, formano il campione analizzato;
# l'insieme delle misure fa da popolazione di riferimento per la simulazione della copertura.
tutte <- observations$abbassamento_mm_anno
x <- tutte[seq_len(p$n)]
statistica <- if (p$statistica == "media") mean else median
stima <- statistica(x)
livello <- as.numeric(p$livello)
alfa <- 1 - livello

# Intervallo analitico: t di Student per la media; per la mediana, intervallo fra due statistiche
# d'ordine scelte con la distribuzione binomiale, valido senza ipotesi sulla forma dei dati.
analitico <- function(x) {
  n <- length(x)
  if (p$statistica == "media") return(mean(x) + c(-1, 1) * qt(1 - alfa / 2, n - 1) * sd(x) / sqrt(n))
  s <- sort(x)
  j <- max(qbinom(alfa / 2, n, 0.5), 1)
  c(s[j], s[n - j + 1])
}
ic_analitico <- analitico(x)

# Intervallo bootstrap percentile: 2000 ricampionamenti con reinserimento del campione.
B <- 2000
repliche <- replicate(B, statistica(sample(x, replace = TRUE)))
ic_boot <- unname(quantile(repliche, c(alfa / 2, 1 - alfa / 2)))

# Copertura simulata: 400 campioni di n misure estratti dall'insieme completo, contati quando
# l'intervallo analitico contiene la statistica dell'insieme completo.
vero <- statistica(tutte)
coperti <- replicate(400, { y <- sample(tutte, p$n, replace = TRUE); ic <- analitico(y); ic[1] <= vero && vero <= ic[2] })
metrics <- metric(
  "Misure usate" = p$n,
  "Stima [mm/anno]" = f(stima, 4),
  "Intervallo analitico, limite inferiore [mm/anno]" = f(ic_analitico[1], 4),
  "Intervallo analitico, limite superiore [mm/anno]" = f(ic_analitico[2], 4),
  "Intervallo bootstrap, limite inferiore [mm/anno]" = f(ic_boot[1], 4),
  "Intervallo bootstrap, limite superiore [mm/anno]" = f(ic_boot[2], 4),
  "Errore standard bootstrap [mm/anno]" = f(sd(repliche), 3),
  "Valore sull’insieme completo [mm/anno]" = f(vero, 4),
  "Copertura simulata dell’intervallo analitico" = f(mean(coperti), 3)
)
data <- data.frame(misura = seq_along(x), valore = x)

# Campione con la stima e i due intervalli; distribuzione bootstrap della statistica.
limiti <- data.frame(metodo = c("Analitico", "Bootstrap"), basso = c(ic_analitico[1], ic_boot[1]),
                     alto = c(ic_analitico[2], ic_boot[2]), y = c(-0.04, -0.08))
g1 <- ggplot(data.frame(x = x), aes(x = x)) +
  geom_histogram(aes(y = after_stat(density)), bins = 25, fill = col_geo[1], alpha = 0.55) +
  geom_vline(xintercept = stima, colour = col_geo[2], linewidth = 1) +
  geom_errorbarh(data = limiti, aes(xmin = basso, xmax = alto, y = y * max(density(x)$y), colour = metodo),
                 inherit.aes = FALSE, height = 0, linewidth = 1.6) +
  scale_colour_manual(values = c(Analitico = col_geo[3], Bootstrap = col_geo[4])) +
  labs(title = "Abbassamento annuo misurato dai chiodi", subtitle = paste0(p$n, " misure; linea: ", p$statistica, "; barre: intervalli al ", livello * 100, "%"),
       x = "Abbassamento [mm/anno]", y = "Densità")
g2 <- ggplot(data.frame(r = repliche), aes(x = r)) +
  geom_histogram(bins = 40, fill = col_geo[1], alpha = 0.7) +
  geom_vline(xintercept = ic_boot, linetype = 2, colour = col_geo[4]) +
  geom_vline(xintercept = vero, colour = col_geo[2], linewidth = 1) +
  labs(title = paste("Distribuzione bootstrap della", p$statistica),
       subtitle = "Tratteggi: intervallo percentile; linea: valore sull’insieme completo",
       x = "Abbassamento [mm/anno]", y = "Repliche")
plots <- list(g1, g2)
