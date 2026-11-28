# Immagini nel continuo e nella banda del metano: una riga per cella, ordinata per riga e colonna della griglia; ogni cella porta la zona e l'area.
o <- observations[order(observations$riga, observations$colonna), ]
nr <- max(o$riga)
nc <- max(o$colonna)
stopifnot(nrow(o) == nr * nc, !anyNA(o[, c("metano", "continuo")]))
matrice <- function(v) matrix(v, nr, nc, byrow = TRUE)
base <- lapply(o[, c("metano", "continuo"), drop = FALSE], matrice)
area <- matrice(o$area)
zona <- matrice(o$zona)

# Indice normalizzato fra banda del metano e continuo; con un denominatore minore di 0,05 la cella resta senza valore.
deriva <- function(base, passo) {
  den <- base$metano + base$continuo
  ifelse(den > 0.05, (base$metano - base$continuo) / den, NA)
}

# Aggregazione a blocchi di k x k celle: media pesata con l'area per le grandezze, somma per l'area, zona
# più frequente per l'appartenenza. Le righe e le colonne che avanzano al margine vengono scartate.
k <- p$fattore
r <- (nr %/% k) * k
s <- (nc %/% k) * k
ir <- (row(area)[1:r, 1:s] - 1) %/% k + 1
ic <- (col(area)[1:r, 1:s] - 1) %/% k + 1
blocco <- function(M, w = area) {
  M <- M[1:r, 1:s]
  w <- w[1:r, 1:s]
  ok <- !is.na(M)
  den <- tapply(ifelse(ok, w, 0), list(ir, ic), sum)
  out <- tapply(ifelse(ok, M * w, 0), list(ir, ic), sum) / den
  out[den == 0] <- NA
  unname(out)
}
zona_k <- unname(tapply(zona[1:r, 1:s], list(ir, ic), function(z) names(which.max(table(z)))))
area_k <- unname(tapply(area[1:r, 1:s], list(ir, ic), sum))
uno <- area * 0 + 1
x_k <- blocco(matrice(o$x), uno)
y_k <- blocco(matrice(o$y), uno)
V <- if (p$ordine == "deriva") blocco(deriva(base, 3)) else deriva(lapply(base, blocco), 3 * k)

# Sintesi per zona con medie pesate per l'area. Il bootstrap estrae con reinserimento blocchi di
# p$blocco x p$blocco celle della griglia analizzata: con blocchi di una cella tratta le celle come
# indipendenti, con blocchi più grandi conserva la dipendenza fra celle vicine.
tab <- data.frame(x = as.vector(x_k), y = as.vector(y_k), v = as.vector(V), zona = as.vector(zona_k),
                  area = as.vector(area_k), id = paste((row(V) - 1) %/% p$blocco, (col(V) - 1) %/% p$blocco))
tab <- tab[!is.na(tab$v), ]
tab$id <- as.integer(factor(tab$id))
nb <- max(tab$id)
somma <- function(x, z) {
  sel <- tab$zona == z
  tapply(x[sel], factor(tab$id[sel], levels = seq_len(nb)), sum, default = 0)
}
pesata <- function(z) sum(somma(tab$v * tab$area, z)) / sum(somma(tab$area, z))
svA <- somma(tab$v * tab$area, "zona chiara")
saA <- somma(tab$area, "zona chiara")
svB <- somma(tab$v * tab$area, "banda scura")
saB <- somma(tab$area, "banda scura")
boot <- replicate(999, {
  b <- sample(nb, nb, replace = TRUE)
  sum(svA[b]) / sum(saA[b]) - sum(svB[b]) / sum(saB[b])
})
boot <- boot[is.finite(boot)]
ci <- quantile(boot, c(0.025, 0.975), names = FALSE)
metrics <- metric(
  "Celle analizzate" = nrow(tab),
  "Lato della cella [°]" = f(3 * k),
  "Media in zona chiara" = f(pesata("zona chiara")),
  "Media in banda scura" = f(pesata("banda scura")),
  "Differenza zona chiara meno banda scura" = f(pesata("zona chiara") - pesata("banda scura")),
  "Limite inferiore al 95%" = f(ci[1]),
  "Limite superiore al 95%" = f(ci[2]),
  "Blocchi del bootstrap" = nb,
  "Media pesata per l’area" = f(sum(tab$v * tab$area) / sum(tab$area)),
  "Media semplice delle celle" = f(mean(tab$v)),
  "Area oltre −0,7 [%]" = f(100 * sum(tab$area[tab$v > -0.7]) / sum(tab$area))
)
data <- data.frame(x = tab$x, y = tab$y, zona = tab$zona, area = tab$area, valore = signif(tab$v, 4))

# Carta della grandezza derivata con i confini fra le zone, tracciati fra celle vicine di zona diversa;
# distribuzione per zona pesata con l'area; distribuzione bootstrap della differenza fra le due zone.
hx <- if (ncol(V) > 1) abs(x_k[1, 2] - x_k[1, 1]) else 1
hy <- if (nrow(V) > 1) abs(y_k[2, 1] - y_k[1, 1]) else 1
lato <- which(zona_k[, -ncol(V), drop = FALSE] != zona_k[, -1, drop = FALSE], arr.ind = TRUE)
sotto <- which(zona_k[-nrow(V), , drop = FALSE] != zona_k[-1, , drop = FALSE], arr.ind = TRUE)
bordi <- rbind(
  data.frame(x = x_k[lato] + hx / 2, xend = x_k[lato] + hx / 2,
             y = y_k[lato] - hy / 2, yend = y_k[lato] + hy / 2),
  data.frame(x = x_k[sotto] - hx / 2, xend = x_k[sotto] + hx / 2,
             y = y_k[sotto] - hy / 2, yend = y_k[sotto] - hy / 2))
g1 <- ggplot(tab, aes(x, y, fill = v)) + geom_raster() +
  geom_segment(data = bordi, aes(x = x, y = y, xend = xend, yend = yend), colour = "white", linewidth = 0.5,
               inherit.aes = FALSE) +
  scale_fill_gradientn(colours = c("#153F56", "#298C9C", "#B8CDB2", "#F1D889", "#AD542F"), name = NULL) +
  labs(title = "Indice del metano",
       subtitle = paste0("Cella di ", 3 * k, "° · ",
                         if (p$ordine == "deriva") "derivata poi aggregata" else "aggregata poi derivata"),
       x = "Longitudine [°]", y = "Latitudine [°]") +
  theme(legend.position = "right", legend.key.height = unit(1.4, "cm"))
g2 <- ggplot(tab, aes(v, colour = zona, weight = area / ave(area, zona, FUN = sum))) +
  geom_density(linewidth = 1, bw = 1.2 * bw.nrd0(tab$v)) + scale_colour_manual(values = col_geo) +
  labs(title = "Distribuzione per zona", subtitle = "Densità pesata con l’area delle celle",
       x = "Indice normalizzato", y = "Densità")
g3 <- ggplot(data.frame(d = boot), aes(d)) + geom_histogram(bins = 30, fill = col_geo[1], colour = "#F5F6F3") +
  geom_vline(xintercept = ci, colour = col_geo[2], linetype = "dashed") +
  labs(title = "Bootstrap della differenza fra le zone",
       subtitle = paste("Blocchi di", p$blocco, "×", p$blocco, "celle ·", nb, "blocchi"),
       x = "zona chiara meno banda scura", y = "Repliche")
plots <- list(g1, g2, g3)
