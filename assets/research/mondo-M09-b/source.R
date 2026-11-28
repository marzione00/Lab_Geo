# Profondità della falda nel pozzo di osservazione: 12 valori per anno a intervalli regolari, con il tempo in anni decimali.
# L'analisi inizia dall'anno scelto e prosegue fino all'ultima osservazione.
d <- data.frame(data = observations$data, t = observations$anno_decimale, y = observations$valore)
stopifnot(!anyNA(d$y), all(diff(d$t) > 0))
d <- d[d$t >= p$anno_iniziale - 1e-6, ]
serie <- ts(d$y, start = c(floor(d$t[1]), round((d$t[1] %% 1) * 12) + 1), frequency = 12)

# Scomposizione STL: la stagione periodica ripete lo stesso ciclo in ogni anno, quella variabile
# (finestra di 7 anni) può cambiare forma e ampiezza da un anno all'altro.
scomp <- stl(serie, s.window = if (p$stagione == "periodica") "periodic" else 7)
comp <- as.data.frame(scomp$time.series)
d$destag <- d$y - comp$seasonal

# Retta della serie destagionalizzata; con il controllo attivo si aggiunge il termine dell'evento
# documentato, una variazione di pendenza dall’apertura del nuovo campo pozzi, nel gennaio 2012, purché l'evento cada almeno un anno dentro il periodo analizzato.
d$evento <- pmax(d$t - 2012, 0)
stima_evento <- p$evento == "incluso" && 2012 > min(d$t) + 1 && 2012 < max(d$t) - 1
modello <- if (stima_evento) lm(destag ~ t + evento, data = d) else lm(destag ~ t, data = d)
s <- summary(modello)$coefficients
d$stima <- fitted(modello)
res <- residuals(modello)

# Autocorrelazione dei residui al ritardo 1 e numerosità efficace n (1 - r1) / (1 + r1): con residui
# dipendenti l'errore standard della pendenza cresce e i gradi di libertà diminuiscono. Il minimo k + 2
# lascia almeno due gradi di libertà al quantile di Student.
r1 <- acf(res, lag.max = 1, plot = FALSE)$acf[2]
n <- nrow(d)
k <- length(coef(modello))
n_eff <- if (p$correzione == "ar1") max(n * (1 - max(r1, 0)) / (1 + max(r1, 0)), k + 2) else n
se <- s["t", 2] * sqrt((n - k) / (n_eff - k))
q <- qt(0.975, n_eff - k)
ampiezza <- function(x) diff(range(x)) / 2
metrics <- metric(
  "Osservazioni" = n,
  "Pendenza [m/anno]" = f(s["t", 1]),
  "Errore standard della pendenza" = f(se, 2),
  "Limite inferiore al 95%" = f(s["t", 1] - q * se),
  "Limite superiore al 95%" = f(s["t", 1] + q * se),
  "Variazione della pendenza dal 2012 [m/anno]" = if (stima_evento) f(s["evento", 1]) else "non stimato",
  "Autocorrelazione dei residui al ritardo 1" = f(r1, 2),
  "Numerosità efficace" = round(n_eff),
  "Ampiezza stagionale del primo anno [m]" = f(ampiezza(comp$seasonal[1:12])),
  "Ampiezza stagionale dell’ultimo anno [m]" = f(ampiezza(tail(comp$seasonal, 12)))
)
data <- data.frame(data = d$data, t = d$t, valore = d$y, trend = round(comp$trend, 3),
                   stagione = round(comp$seasonal, 3), destagionalizzata = round(d$destag, 3),
                   residuo = round(res, 3))

# Serie con il trend STL e la retta stimata; componenti della scomposizione; autocorrelazione dei
# residui della retta fino a due anni di ritardo.
g1 <- ggplot(d, aes(t)) +
  geom_line(aes(y = y, colour = "Osservazioni"), linewidth = 0.4, alpha = 0.7) +
  geom_line(aes(y = comp$trend, colour = "Trend STL"), linewidth = 1) +
  geom_line(aes(y = stima, colour = "Retta stimata"), linewidth = 1, linetype = "22") +
  geom_vline(xintercept = 2012, colour = "grey40", linetype = "dotted") +
  annotate("label", x = 2012, y = max(d$y), label = "Nuovo campo pozzi", size = 3.8,
           label.size = 0, fill = "#F5F6F3", hjust = 0.5, vjust = 1) +
  coord_cartesian(xlim = range(d$t)) +
  scale_colour_manual(values = c("Osservazioni" = "grey55", "Trend STL" = col_geo[1],
                                 "Retta stimata" = col_geo[2])) +
  labs(title = "Profondità della falda",
       subtitle = paste("Dal", p$anno_iniziale, "· stagione", p$stagione, "· evento",
                        if (stima_evento) "stimato" else "non stimato"),
       x = "Anno", y = "Profondità dal piano campagna [m]")
lunga <- data.frame(t = rep(d$t, 3), valore = c(comp$trend, comp$seasonal, comp$remainder),
                    componente = factor(rep(c("Trend", "Stagione", "Resto"), each = n),
                                        levels = c("Trend", "Stagione", "Resto")))
g2 <- ggplot(lunga, aes(t, valore)) + geom_line(colour = col_geo[1], linewidth = 0.5) +
  facet_wrap(~componente, ncol = 1, scales = "free_y") +
  labs(title = "Componenti della scomposizione STL", subtitle = paste("Stagione", p$stagione),
       x = "Anno", y = "m")
a <- acf(res, lag.max = 2 * 12, plot = FALSE)
ac <- data.frame(lag = as.vector(a$lag)[-1], r = as.vector(a$acf)[-1])
g3 <- ggplot(ac, aes(lag, r)) + geom_hline(yintercept = 0, colour = "grey50") +
  geom_hline(yintercept = c(-1, 1) * 1.96 / sqrt(n), colour = col_geo[2], linetype = "dashed") +
  geom_segment(aes(xend = lag, yend = 0), colour = col_geo[1], linewidth = 0.8) +
  labs(title = "Autocorrelazione dei residui della retta", subtitle = "Linee tratteggiate: ±1,96/√n",
       x = "Ritardo [mesi]", y = "Autocorrelazione")
plots <- list(g1, g2, g3)
