# Profilo di la portata per unità di larghezza lungo la distanza dalla sponda: 201 misure equispaziate.
x <- observations$distanza_m
y <- observations$profondita_m * observations$velocita_ms
stopifnot(length(x) == 201, all(abs(diff(diff(x))) < 1e-6 * diff(range(x))))

# Tre regole di integrazione sulle misure conservate, a coppie di intervalli di ampiezza h:
# punto medio (rettangolo largo 2h sul punto centrale), trapezi e Simpson, che le combina.
integra <- function(x, y, metodo) {
  n <- length(x) - 1
  stopifnot(n %% 2 == 0)
  h <- diff(x)
  i <- seq(1, n, by = 2)
  switch(metodo,
    medio = sum(2 * h[i] * y[i + 1]),
    trapezi = sum(h * (y[-1] + y[-length(y)]) / 2),
    simpson = sum(h[i] / 3 * (y[i] + 4 * y[i + 1] + y[i + 2])))
}
passo <- as.integer(p$passo)
idx <- seq(1, length(x), by = passo)
stima <- integra(x[idx], y[idx], p$metodo) * 1
riferimento <- integra(x, y, "simpson") * 1

# Errore relativo per tutti i passi e i tre metodi. L'ordine di convergenza è la pendenza della retta
# fra log(errore) e log(passo) per il metodo scelto, stimata sui passi da quello scelto in su.
passi <- c(1, 2, 4, 5, 10, 20, 25, 50)
err <- expand.grid(passo = passi, metodo = c("medio", "trapezi", "simpson"), stringsAsFactors = FALSE)
err$errore <- mapply(function(k, m) {
  j <- seq(1, length(x), by = k)
  abs(integra(x[j], y[j], m) * 1 - riferimento) / abs(riferimento) * 100
}, err$passo, err$metodo)
e1 <- err$errore[err$passo == passo & err$metodo == p$metodo]
scelti <- err[err$metodo == p$metodo & err$passo >= passo & err$errore > 0, ]
ordine <- if (nrow(scelti) >= 3) unname(coef(lm(log10(errore) ~ log10(passo), data = scelti))[2]) else NA_real_
metrics <- metric(
  "Punti usati" = length(idx),
  "Distanza fra le verticali [m]" = f(passo * diff(x[1:2]), 3),
  "Portata stimata [m³/s]" = f(stima, 4),
  "Riferimento con tutti i punti" = f(riferimento, 4),
  "Errore relativo [%]" = f(e1, 2),
  "Ordine di convergenza stimato" = f(ordine, 2)
)
data <- data.frame(x = x[idx], y = y[idx])
names(data) <- c("distanza_m", "portata_unitaria_m2s")

# Profilo completo con i punti usati e la loro interpolazione; errore relativo contro il passo.
tutti <- data.frame(x = x, y = y)
g1 <- ggplot(tutti, aes(x = x, y = y)) +
  geom_area(data = data.frame(x = x[idx], y = y[idx]), fill = col_geo[1], alpha = 0.18) +
  geom_line(colour = "grey55") +
  geom_point(data = data.frame(x = x[idx], y = y[idx]), colour = col_geo[2], size = 2) +
  labs(title = "Portata per unità di larghezza lungo la sezione", subtitle = paste(length(idx), "punti usati, metodo:", p$metodo),
       x = "Distanza dalla sponda sinistra [m]", y = "Profondità per velocità [m²/s]")
err$h <- err$passo * diff(x[1:2])
g2 <- ggplot(err[err$errore > 0, ], aes(x = h, y = errore, colour = metodo)) +
  geom_line(linewidth = 1) + geom_point(size = 2) +
  geom_point(data = data.frame(h = passo * diff(x[1:2]), errore = e1)[e1 > 0, ], aes(x = h, y = errore),
             inherit.aes = FALSE, shape = 21, size = 5, colour = "black") +
  scale_x_log10() + scale_y_log10() + scale_colour_manual(values = col_geo[1:3]) +
  labs(title = "Errore relativo e passo di campionamento",
       subtitle = "Riferimento: Simpson con tutte le misure; cerchio: scelta corrente",
       x = "Distanza fra le verticali [m]", y = "Errore relativo [%]")
plots <- list(g1, g2)
