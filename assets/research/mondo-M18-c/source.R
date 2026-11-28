# Direzioni di immersione delle lamine oblique: azimut in gradi da nord in senso orario, con il verso della corrente. Il controllo della declinazione ruota
# tutte le misure; quello del trattamento sceglie fra direzioni e assi, con gli angoli raddoppiati.
d <- observations
stopifnot(all(c("gruppo", "azimut") %in% names(d)), all(d$azimut >= 0 & d$azimut < 360),
          all(d$gruppo %in% c("inferiore", "superiore")))
k <- if (p$trattamento == "assiale") 2 else 1
giro <- 360 / k
a <- (d$azimut + p$declinazione) %% giro
sel <- switch(p$campione, tutti = rep(TRUE, nrow(d)), g1 = d$gruppo == "inferiore", g2 = d$gruppo == "superiore")
x <- a[sel]

# Statistiche circolari sugli angoli moltiplicati per k: direzione media, lunghezza media del risultante,
# deviazione standard circolare, concentrazione di von Mises e test di Rayleigh; media aritmetica a confronto.
rad <- pi / 180
media_c <- function(v) (atan2(mean(sin(k * v * rad)), mean(cos(k * v * rad))) / rad / k) %% giro
erre <- function(v) sqrt(mean(sin(k * v * rad))^2 + mean(cos(k * v * rad))^2)
scarto <- function(v, m) (v - m + giro / 2) %% giro - giro / 2
kappa <- function(r) {
  if (r < 0.53) return(2 * r + r^3 + 5 * r^5 / 6)
  if (r < 0.85) return(-0.4 + 1.39 * r + 0.43 / (1 - r))
  1 / (r^3 - 4 * r^2 + 3 * r)
}
n <- length(x)
m <- media_c(x)
R <- erre(x)
p_rayleigh <- min(1, exp(sqrt(1 + 4 * n + 4 * (n^2 - (n * R)^2)) - (1 + 2 * n)))
ang <- function(v) f(round(v, 1) %% giro, 4)

# Intervallo bootstrap della direzione media e differenza fra le direzioni medie dei due gruppi, con 1000
# ricampionamenti; gli scarti sono riportati nell'intervallo da −giro/2 a giro/2 prima dei quantili.
B <- 1000
boot <- replicate(B, scarto(media_c(sample(x, n, TRUE)), m))
x1 <- a[d$gruppo == "inferiore"]
x2 <- a[d$gruppo == "superiore"]
diff12 <- scarto(media_c(x2), media_c(x1))
boot12 <- replicate(B, scarto(media_c(sample(x2, length(x2), TRUE)), media_c(sample(x1, length(x1), TRUE))))
ci <- quantile(boot, c(0.025, 0.975), names = FALSE)
ci12 <- quantile(scarto(boot12, diff12), c(0.025, 0.975), names = FALSE) + diff12
metrics <- metric(
  "Misure" = n,
  "Direzione media circolare [°]" = ang(m),
  "Media aritmetica degli angoli [°]" = ang(mean(x)),
  "Lunghezza media del risultante" = f(R, 2),
  "Deviazione standard circolare [°]" = f(round(sqrt(-2 * log(R)) / rad / k, 1), 4),
  "Concentrazione di von Mises" = f(kappa(R), 2),
  "p del test di Rayleigh" = if (p_rayleigh < 0.001) "< 0.001" else f(p_rayleigh, 2),
  "Limite inferiore al 95% [°]" = ang(m + ci[1]),
  "Limite superiore al 95% [°]" = ang(m + ci[2]),
  "Direzione media di inferiore [°]" = ang(media_c(x1)),
  "Direzione media di superiore [°]" = ang(media_c(x2)),
  "Differenza superiore meno inferiore [°]" = f(round(diff12, 1), 4),
  "Limite inferiore della differenza [°]" = f(round(ci12[1], 1), 4),
  "Limite superiore della differenza [°]" = f(round(ci12[2], 1), 4)
)
data <- data.frame(misura = d$misura, gruppo = d$gruppo, azimut = d$azimut, azimut_ruotato = a,
                   selezionato = sel)

# Diagramma a rosa con direzione circolare e media aritmetica; direzioni dei due gruppi con i vettori medi;
# medie circolare e aritmetica di misure ruotate, riportate al riferimento iniziale.
rosa <- data.frame(ang = if (k == 2) c(x, x + 180) else x)
g1 <- ggplot(rosa, aes(ang)) +
  geom_histogram(breaks = seq(0, 360, 10), fill = col_geo[1], colour = "#F5F6F3", boundary = 0) +
  annotate("segment", x = c(m, m + 180)[seq_len(k)], xend = c(m, m + 180)[seq_len(k)], y = 0,
           yend = R * max(table(cut(rosa$ang, seq(0, 360, 10)))), colour = "#122D3B", linewidth = 1.4) +
  geom_vline(xintercept = mean(x), linetype = "dashed", colour = col_geo[2]) +
  coord_polar(start = 0) + scale_x_continuous(limits = c(0, 360), breaks = seq(0, 315, 45)) +
  labs(title = "Diagramma a rosa",
       subtitle = "Linea scura: direzione media circolare · tratteggio: media aritmetica", x = NULL, y = NULL)
pt <- data.frame(ang = a, r = ifelse(d$gruppo == "inferiore", 1, 1.15), gruppo = d$gruppo)
vm <- data.frame(ang = c(media_c(x1), media_c(x2)), r = c(erre(x1), erre(x2)), gruppo = c("inferiore", "superiore"))
if (k == 2) {
  pt <- rbind(pt, transform(pt, ang = ang + 180))
  vm <- rbind(vm, transform(vm, ang = ang + 180))
}
g2 <- ggplot(pt, aes(ang, r, colour = gruppo)) + geom_point(alpha = 0.6, size = 1.8) +
  geom_segment(data = vm, aes(x = ang, xend = ang, y = 0, yend = r), linewidth = 1.4) +
  scale_colour_manual(values = col_geo[1:2]) + coord_polar(start = 0) +
  scale_x_continuous(limits = c(0, 360), breaks = seq(0, 315, 45)) + scale_y_continuous(limits = c(0, 1.2)) +
  labs(title = "Direzioni dei gruppi", subtitle = "Segmenti: direzione media e lunghezza media del risultante",
       x = NULL, y = NULL)
rot <- seq(-180, 180, 5)
med <- t(sapply(rot, function(r) {
  v <- (x + r) %% giro
  m + scarto(c(media_c(v), mean(v)) - r, m)
}))
rot_d <- data.frame(rotazione = rep(rot, 2), media = c(med[, 1], med[, 2]),
                    tipo = rep(c("Circolare", "Aritmetica"), each = length(rot)))
g3 <- ggplot(rot_d, aes(rotazione, media, colour = tipo)) + geom_line(linewidth = 1) +
  scale_colour_manual(values = c("Circolare" = "#122D3B", "Aritmetica" = col_geo[2])) +
  labs(title = "Medie dopo una rotazione", subtitle = "Misure ruotate, medie riportate al riferimento iniziale",
       x = "Rotazione applicata [°]", y = "Media [°]")
plots <- list(g1, g2, g3)
