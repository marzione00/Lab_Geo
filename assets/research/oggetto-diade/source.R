# Griglia di frequenze fra 1 e 6 ore di periodo, con passo fine rispetto alla durata delle osservazioni.
durata <- diff(range(observations$tempo_h))
freq <- seq(1 / 6, 1, by = 1 / (10 * durata))
y <- observations$flusso
tss <- sum((y - mean(y))^2)

# Periodogramma dei minimi quadrati: per ogni periodo una serie di Fourier con p$armoniche armoniche.
potenza <- vapply(freq, function(fr) {
  fase <- 2 * pi * fr * observations$tempo_h
  armoniche <- lapply(seq_len(p$armoniche), function(k) cbind(cos(k * fase), sin(k * fase)))
  X <- cbind(1, do.call(cbind, armoniche))
  1 - sum(.lm.fit(X, y)$residuals^2) / tss
}, numeric(1))
periodo <- 1 / freq[which.max(potenza)]

# Curva ripiegata sul periodo stimato e media per classi di fase;
# la fase 0 è il centro della classe con il flusso medio minimo.
fase <- (observations$tempo_h / periodo) %% 1
classi <- cut(fase, seq(0, 1, length.out = 51), include.lowest = TRUE)
media <- tapply(observations$flusso, classi, mean)
minimo <- seq(0.01, 0.99, by = 0.02)[which.min(media)]
fase <- ((fase - minimo + 0.5) %% 1) - 0.5
classi <- cut(fase, seq(-0.5, 0.5, length.out = 51), include.lowest = TRUE)
media <- tapply(observations$flusso, classi, mean)
centri <- seq(-0.49, 0.49, by = 0.02)
fuori <- median(media[abs(centri) > 0.15])
profondita <- 1 - min(media) / fuori
sotto <- centri[media < (fuori + min(media)) / 2]
durata_min <- (max(sotto) - min(sotto) + 0.02) * periodo * 60
data <- data.frame(fase = centri, flusso_medio = as.numeric(media))
metrics <- metric(
  "Misure" = nrow(observations),
  "Periodo stimato [h]" = f(periodo, 4),
  "Frazione di varianza spiegata" = f(max(potenza)),
  "Profondità dell’eclisse" = f(profondita),
  "Durata dell’eclisse a metà profondità [min]" = f(durata_min)
)

# Periodogramma e curva di luce ripiegata con la media per classi di fase.
g1 <- ggplot(data.frame(periodo = 1 / freq, potenza = potenza), aes(x = periodo, y = potenza)) +
  geom_line(colour = col_geo[1]) + geom_vline(xintercept = periodo, linetype = 2, colour = col_geo[2]) +
  labs(title = "Periodogramma dei minimi quadrati",
       subtitle = paste(p$armoniche, "armoniche per ogni periodo di prova"),
       x = "Periodo di prova [ore]", y = "Frazione di varianza spiegata")
g2 <- ggplot(data.frame(fase = fase, flusso = observations$flusso), aes(x = fase, y = flusso)) +
  geom_point(colour = col_geo[1], alpha = 0.45, size = 1.4) +
  geom_line(data = data, aes(x = fase, y = flusso_medio), colour = col_geo[2], linewidth = 1) +
  labs(title = "Curva di luce ripiegata",
       subtitle = paste0("Periodo di ", format(round(periodo, 4), decimal.mark = ","),
                         " ore; linea: media per classi di fase"),
       x = "Fase orbitale (0 = centro dell’eclisse)", y = "Flusso relativo")
plots <- list(g1, g2)
