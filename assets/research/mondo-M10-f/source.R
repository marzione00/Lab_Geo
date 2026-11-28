# Temperatura superficiale del mare alla boa: valori mensili. Le ultime p$orizzonte osservazioni restano da parte come verifica e
# nessun metodo le vede durante la stima.
y <- observations$valore
stopifnot(!anyNA(y), p$trasformazione == "nessuna" || all(y > 0))
h <- p$orizzonte
n <- length(y) - h
tr <- ts(y[1:n], start = c(observations$anno[1], observations$mese[1]), frequency = 12)
verifica <- y[(n + 1):(n + h)]
z <- if (p$trasformazione == "log") log(tr) else tr
torna <- if (p$trasformazione == "log") exp else identity

# Ogni metodo restituisce la previsione centrale e la sua deviazione standard per i passi 1, ..., h,
# nella scala della stima. I quattro riferimenti usano le formule della varianza degli errori dei
# metodi semplici; Holt-Winters e ARIMA ricavano le bande dal modello stimato.
passi <- seq_len(h)
mese <- cycle(z)
prevedi <- function(metodo) {
  T <- length(z)
  switch(metodo,
    climatologia = { media <- tapply(z, mese, mean); r <- z - media[mese]
      list(f = media[(n + passi - 1) %% 12 + 1], s = rep(sd(r) * sqrt(1 + 12 / T), h)) },
    ultimo = list(f = rep(z[T], h), s = sd(diff(z)) * sqrt(passi)),
    stagionale = list(f = z[T - 12 + (passi - 1) %% 12 + 1],
                      s = sd(diff(z, lag = 12)) * sqrt((passi - 1) %/% 12 + 1)),
    deriva = { b <- (z[T] - z[1]) / (T - 1)
      list(f = z[T] + b * passi, s = sd(diff(z) - b) * sqrt(passi * (1 + passi / (T - 1)))) },
    holtwinters = { pr <- predict(HoltWinters(z), h, prediction.interval = TRUE, level = 0.95)
      list(f = as.numeric(pr[, "fit"]), s = as.numeric(pr[, "upr"] - pr[, "fit"]) / qnorm(0.975)) },
    arima = { tendenza <- FALSE
      fit <- arima(z, order = c(1, 0, 0), seasonal = list(order = c(0, 1, 1), period = 12),
                   xreg = if (tendenza) seq_len(T))
      pr <- predict(fit, h, newxreg = if (tendenza) T + passi)
      list(f = as.numeric(pr$pred), s = as.numeric(pr$se)) })
}

# Errori sull'insieme di verifica, nella scala originale: il metodo scelto in dettaglio, tutti i metodi
# per il confronto. Con i logaritmi la previsione riportata è la mediana, exp della previsione centrale.
metodi <- c("climatologia", "ultimo", "stagionale", "deriva", "holtwinters", "arima")
tutti <- lapply(setNames(metodi, metodi), prevedi)
mae <- sapply(tutti, function(m) mean(abs(torna(m$f) - verifica)))
scelto <- tutti[[p$metodo]]
prev <- torna(scelto$f)
basso <- torna(scelto$f - qnorm(0.975) * scelto$s)
alto <- torna(scelto$f + qnorm(0.975) * scelto$s)
errore <- prev - verifica
metrics <- metric(
  "Mesi di stima" = n,
  "MAE [°C]" = f(mae[[p$metodo]]),
  "RMSE [°C]" = f(sqrt(mean(errore^2))),
  "MAE dei primi 3 mesi [°C]" = f(mean(abs(errore[1:3]))),
  "Rapporto con il MAE della climatologia" = f(mae[[p$metodo]] / mae[["climatologia"]]),
  "Copertura dell’intervallo al 95% [%]" = f(100 * mean(verifica >= basso & verifica <= alto)),
  "Previsione centrale più bassa [°C]" = f(min(prev)),
  "Limite inferiore più basso [°C]" = f(min(basso)),
  "Metodo con il MAE minimo" = names(which.min(mae))
)
data <- data.frame(anno = observations$anno[(n + 1):(n + h)], mese = observations$mese[(n + 1):(n + h)],
                   osservato = verifica, previsto = signif(prev, 4), basso = signif(basso, 4),
                   alto = signif(alto, 4))

# Ultimi anni della serie con la previsione e l'intervallo al 95%; MAE di tutti i metodi; errore
# assoluto per passo di previsione del metodo scelto e del riferimento.
tempo <- observations$anno + (observations$mese - 0.5) / 12
vista <- max(1, n - 72):(n + h)
storia <- data.frame(t = tempo[vista], y = y[vista])
fut <- data.frame(t = tempo[(n + 1):(n + h)], prev = prev, basso = basso, alto = alto)
g1 <- ggplot() +
  geom_ribbon(data = fut, aes(t, ymin = basso, ymax = alto), fill = col_geo[2], alpha = 0.18) +
  geom_line(data = storia, aes(t, y), colour = "grey35", linewidth = 0.6) +
  geom_line(data = fut, aes(t, prev), colour = col_geo[2], linewidth = 1) +
  geom_vline(xintercept = tempo[n] + 1 / 24, linetype = "dashed", colour = "grey45") +
  labs(title = "Temperatura superficiale e previsione",
       subtitle = paste("Metodo:", p$metodo, "· banda al 95% · trasformazione:", p$trasformazione),
       x = "Anno", y = "Temperatura [°C]")
confronto <- data.frame(metodo = factor(metodi, levels = metodi[order(mae)]), mae = mae,
                        scelto = ifelse(metodi == p$metodo, "Metodo scelto", "Altri metodi"))
g2 <- ggplot(confronto, aes(mae, metodo, fill = scelto)) + geom_col(width = 0.65) +
  scale_fill_manual(values = c("Metodo scelto" = col_geo[2], "Altri metodi" = col_geo[1])) +
  labs(title = "Errore medio assoluto dei sei metodi", subtitle = paste("Verifica sugli ultimi", h, "mesi"),
       x = "MAE [°C]", y = NULL)
confrontati <- unique(c(p$metodo, "climatologia"))
passo <- do.call(rbind, lapply(confrontati, function(m)
  data.frame(passo = passi, errore = abs(torna(tutti[[m]]$f) - verifica), metodo = m)))
g3 <- ggplot(passo, aes(passo, errore, colour = metodo)) + geom_line(linewidth = 0.9) + geom_point(size = 1.8) +
  scale_colour_manual(values = setNames(col_geo[c(2, 1)][seq_along(confrontati)], confrontati)) +
  labs(title = "Errore assoluto per passo di previsione", subtitle = "Metodo scelto e riferimento",
       x = "Passo [mesi]", y = "Errore assoluto [°C]")
plots <- list(g1, g2, g3)
