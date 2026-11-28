# Stazioni fotografiche del fondale: coordinate in km, blocco spaziale, classe osservata e variabili esplicative.
# La classe positiva è noduli; ogni blocco forma un gruppo della validazione spaziale.
d <- observations
v <- c("profondita_m", "pendenza_gradi", "sedimentazione_mm_ka", "retrodiffusione_db")
stopifnot(all(c("x_km", "y_km", "blocco", "classe", v) %in% names(d)),
          all(d$classe %in% c("assenti", "noduli")), !anyNA(d[v]))
y <- as.integer(d$classe == "noduli")
X <- as.matrix(d[v])
nb <- length(unique(d$blocco))

# Modelli: regressione logistica, k vicini più prossimi e albero di classificazione (cart_fit, helper del
# laboratorio). Media e deviazione standard per la standardizzazione vengono dal solo insieme di stima.
adatta <- function(Xs, ys, Xt) {
  if (p$scala == "standard") {
    m <- colMeans(Xs)
    s <- apply(Xs, 2, sd)
    Xs <- scale(Xs, m, s)
    Xt <- scale(Xt, m, s)
  }
  if (p$modello == "logistica") {
    b <- glm.fit(cbind(1, Xs), ys, family = binomial())$coefficients
    return(plogis(drop(cbind(1, Xt) %*% b)))
  }
  if (startsWith(p$modello, "knn")) {
    k <- as.integer(sub("knn", "", p$modello))
    D <- outer(rowSums(Xt^2), rowSums(Xs^2), "+") - 2 * Xt %*% t(Xs)
    return(apply(D, 1, function(r) mean(ys[order(r)[seq_len(k)]])))
  }
  cart_predict(cart_fit(Xs, ys, depth = as.integer(sub("albero", "", p$modello)), minleaf = 5), Xt)
}

# Validazione incrociata con gruppi casuali e con i blocchi spaziali, lo stesso numero di gruppi; stima sul
# campione intero. Le metriche a soglia usano p$soglia; AUC e punteggio di Brier usano le probabilità.
valida <- function(gruppi) {
  prob <- numeric(length(y))
  for (g in unique(gruppi)) {
    t <- gruppi == g
    prob[t] <- adatta(X[!t, , drop = FALSE], y[!t], X[t, , drop = FALSE])
  }
  prob
}
casuale <- sample(rep(seq_len(nb), length.out = nrow(d)))
P <- list(stima = adatta(X, y, X), casuale = valida(casuale), spaziale = valida(d$blocco))
prob <- P[[p$validazione]]
bilanciata <- function(pr) 100 * (mean(pr[y == 1] >= p$soglia) + mean(pr[y == 0] < p$soglia)) / 2
auc <- function(pr) (sum(rank(pr)[y == 1]) - sum(y) * (sum(y) + 1) / 2) / (sum(y) * sum(1 - y))
classe <- prob >= p$soglia
metrics <- metric(
  "Siti" = nrow(d),
  "Prevalenza di noduli [%]" = f(100 * mean(y)),
  "Gruppi di validazione" = nb,
  "Accuratezza [%]" = f(100 * mean(classe == (y == 1))),
  "Accuratezza bilanciata [%]" = f(bilanciata(prob)),
  "Sensibilità [%]" = f(100 * mean(classe[y == 1])),
  "Specificità [%]" = f(100 * mean(!classe[y == 0])),
  "AUC" = f(auc(prob)),
  "Punteggio di Brier" = f(mean((prob - y)^2)),
  "Accuratezza bilanciata sul campione di stima [%]" = f(bilanciata(P$stima)),
  "Accuratezza bilanciata con validazione casuale [%]" = f(bilanciata(P$casuale)),
  "Accuratezza bilanciata con validazione spaziale [%]" = f(bilanciata(P$spaziale)),
  "AUC con validazione casuale" = f(auc(P$casuale)),
  "AUC con validazione spaziale" = f(auc(P$spaziale))
)
data <- data.frame(d[c("sito", "x_km", "y_km", "blocco", "classe")], probabilita = round(prob, 4),
                   esito = ifelse(classe == (y == 1), "Corretto", "Errato"))

# Mappa degli esiti nella validazione scelta con i numeri dei blocchi; curve ROC sul campione di stima e
# nelle due validazioni; probabilità previste per le due classi con la soglia.
centri <- aggregate(cbind(x_km, y_km) ~ blocco, data = d, FUN = mean)
g1 <- ggplot(data, aes(x_km, y_km)) +
  geom_text(data = centri, aes(label = blocco), colour = "grey75", size = 9, fontface = "bold") +
  geom_point(aes(colour = esito, shape = classe), size = 2.2) +
  scale_colour_manual(values = c("Corretto" = col_geo[1], "Errato" = col_geo[2])) + coord_equal() +
  labs(title = "Esiti della classificazione",
       subtitle = paste("Validazione", p$validazione, "· numeri: blocchi"), x = "Est [km]", y = "Nord [km]")
roc <- do.call(rbind, lapply(names(P), function(nm) {
  s <- sort(unique(c(-Inf, P[[nm]], Inf)), decreasing = TRUE)
  data.frame(curva = nm, fpr = sapply(s, function(t) mean(P[[nm]][y == 0] >= t)),
             tpr = sapply(s, function(t) mean(P[[nm]][y == 1] >= t)))
}))
roc$curva <- factor(roc$curva, c("stima", "casuale", "spaziale"),
                    c("Campione di stima", "Validazione casuale", "Validazione spaziale"))
g2 <- ggplot(roc, aes(fpr, tpr, colour = curva)) + geom_abline(colour = "grey70") + geom_path(linewidth = 1) +
  scale_colour_manual(values = c("#122D3B", col_geo[1], col_geo[2])) + coord_equal() +
  labs(title = "Curve ROC", subtitle = paste("Modello", p$modello), x = "Falsi positivi [frazione]",
       y = "Veri positivi [frazione]")
g3 <- ggplot(data, aes(probabilita, fill = classe)) +
  geom_histogram(breaks = seq(0, 1, 0.05), position = "identity", alpha = 0.55, colour = NA) +
  geom_vline(xintercept = p$soglia, linetype = "dashed", colour = "grey40") +
  scale_fill_manual(values = setNames(col_geo[1:2], c("assenti", "noduli"))) +
  labs(title = "Probabilità previste", subtitle = paste("Validazione", p$validazione, "· tratteggio: soglia"),
       x = "Probabilità di noduli", y = "Siti")
plots <- list(g1, g2, g3)
