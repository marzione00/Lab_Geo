# Posizioni delle risonanze di moto medio con il gigante a 5,2 UA: a = a_G (q/p)^(2/3).
giant <- 5.2
res <- data.frame(risonanza = c("3:1", "5:2", "7:3", "2:1"), p = c(3, 5, 7, 2), q = c(1, 2, 3, 1))
res$a <- giant * (res$q / res$p)^(2 / 3)
a0 <- res$a[res$risonanza == p$risonanza]

# Conteggio nella finestra centrata sulla risonanza e nelle due bande laterali,
# ciascuna larga quanto la finestra; la loro media stima il conteggio senza risonanza.
conta <- function(x, centro, w) {
  dentro <- sum(abs(x - centro) <= w)
  lati <- sum(x >= centro - 3 * w & x < centro - w) + sum(x > centro + w & x <= centro + 3 * w)
  c(osservati = dentro, attesi = lati / 2)
}
tabella <- do.call(rbind, lapply(seq_len(nrow(res)), function(k) {
  sa <- conta(observations$a_UA, res$a[k], p$finestra)
  sr <- conta(observations$r_UA, res$a[k], p$finestra)
  data.frame(risonanza = res$risonanza[k], a_UA = round(res$a[k], 3),
             osservati_a = sa[["osservati"]], attesi_a = sa[["attesi"]],
             p_a = ppois(sa[["osservati"]], sa[["attesi"]]),
             osservati_r = sr[["osservati"]], attesi_r = sr[["attesi"]])
}))
data <- tabella
riga <- tabella[tabella$risonanza == p$risonanza, ]
metrics <- metric(
  "Asteroidi nel catalogo" = nrow(observations),
  "Semiasse della risonanza [UA]" = f(a0, 4),
  "Semiassi nella finestra" = riga$osservati_a,
  "Attesi dalle bande laterali" = f(riga$attesi_a),
  "Probabilità di Poisson di un valore così basso" = format(riga$p_a, digits = 3),
  "Distanze istantanee nella finestra" = riga$osservati_r,
  "Attese dalle bande laterali (distanze)" = f(riga$attesi_r)
)

# Istogrammi con la stessa larghezza delle classi per il semiasse e per la distanza istantanea.
lungo <- rbind(data.frame(valore = observations$a_UA, grandezza = "Semiasse maggiore a"),
               data.frame(valore = observations$r_UA, grandezza = "Distanza istantanea r"))
lungo$grandezza <- factor(lungo$grandezza, levels = c("Semiasse maggiore a", "Distanza istantanea r"))
g1 <- ggplot(lungo, aes(x = valore)) +
  geom_histogram(binwidth = p$larghezza, boundary = 1.9, fill = col_geo[1], colour = NA) +
  geom_vline(data = res, aes(xintercept = a), linetype = 2, colour = col_geo[2]) +
  facet_wrap(~grandezza, ncol = 1) + coord_cartesian(xlim = c(1.9, 4.3)) +
  labs(title = "Semiassi e distanze degli asteroidi di Lapis",
       subtitle = paste0("Classi di ", format(p$larghezza, decimal.mark = ","),
                         " UA; tratteggio: risonanze con il gigante"),
       x = "UA", y = "Asteroidi per classe")

# Ingrandimento della risonanza scelta: finestra centrale ombreggiata e bande laterali.
vicini <- observations[abs(observations$a_UA - a0) <= 4 * p$finestra, ]
g2 <- ggplot(vicini, aes(x = a_UA)) +
  annotate("rect", xmin = a0 - p$finestra, xmax = a0 + p$finestra,
           ymin = -Inf, ymax = Inf, fill = col_geo[2], alpha = 0.12) +
  geom_histogram(binwidth = p$finestra / 4, boundary = a0, fill = col_geo[1], colour = NA) +
  geom_vline(xintercept = a0, linetype = 2, colour = col_geo[2]) +
  labs(title = paste("Risonanza", p$risonanza, "con il gigante"),
       subtitle = paste0("Finestra di semiampiezza ", format(p$finestra, decimal.mark = ","),
                         " UA (ombreggiata) e bande laterali"),
       x = "Semiasse maggiore [UA]", y = "Asteroidi per classe")
plots <- list(g1, g2)
