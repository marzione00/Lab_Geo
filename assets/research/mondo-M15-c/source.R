# Campioni di pioggia: ogni riga è una misura con identificativo del campione, gruppo e giudizio di qualità.
# Il contratto conserva le righe nel dominio fisico, con pH compreso fra 2 e 9, e calcola la concentrazione di ioni idrogeno in µmol/L.
d <- observations
stopifnot(all(c("id", "gruppo", "qualita") %in% names(d)), all(d$gruppo %in% c("prima", "dopo")),
          all(d$qualita %in% c("buona", "dubbia")))
valido <- with(d, ph > 2 & ph < 9)
valido[is.na(valido)] <- FALSE
d <- d[valido, ]
d$valore <- with(d, 10^(6 - ph))
stopifnot(all(is.finite(d$valore)), all(d$valore > 0))

# Ogni universo combina quattro scelte: righe ripetute dello stesso campione, valori anomali, qualità e
# stimatore. La stima è il rapporto fra lo stimatore del gruppo dopo e quello del gruppo prima; un universo
# è compatibile con il valore archiviato se ne dista meno della tolleranza relativa.
prepara <- function(d, ripetute, anomali, qualita) {
  if (qualita == "buone") d <- d[d$qualita == "buona", ]
  if (ripetute == "prima") d <- d[!duplicated(d$id), ]
  if (ripetute == "media") d <- aggregate(valore ~ id + gruppo, data = d, FUN = mean)
  if (anomali == "esclusi") {
    z <- ave(log(d$valore), d$gruppo, FUN = function(v) (v - median(v)) / mad(v))
    d <- d[abs(z) <= 3.5, ]
  }
  d
}
stima <- function(v, s) switch(s, media = mean(v), mediana = median(v), geometrica = exp(mean(log(v))))
rapporto <- function(d, s) stima(d$valore[d$gruppo == "dopo"], s) / stima(d$valore[d$gruppo == "prima"], s)
U <- expand.grid(ripetute = c("tutte", "prima", "media"), anomali = c("conservati", "esclusi"),
                 qualita = c("tutte", "buone"), stimatore = c("media", "mediana", "geometrica"),
                 stringsAsFactors = FALSE)
U$rapporto <- mapply(function(r, a, q, s) rapporto(prepara(d, r, a, q), s),
                     U$ripetute, U$anomali, U$qualita, U$stimatore)
archiviato <- 0.66
U$compatibile <- abs(U$rapporto / archiviato - 1) <= p$tolleranza / 100
k <- which(U$ripetute == p$ripetute & U$anomali == p$anomali & U$qualita == p$qualita &
             U$stimatore == p$stimatore)

# Bootstrap entro i gruppi nell'universo scelto, ripetuto con 20 semi consecutivi a partire da p$seed:
# la dispersione dei limiti fra i semi misura quanto il risultato dipende dal seme con p$repliche repliche.
x <- prepara(d, p$ripetute, p$anomali, p$qualita)
a <- x$valore[x$gruppo == "prima"]
b <- x$valore[x$gruppo == "dopo"]
mediane <- function(M) {
  S <- matrix(M[order(row(M), M)], nrow(M), byrow = TRUE)
  (S[, (ncol(M) + 1) %/% 2] + S[, ncol(M) %/% 2 + 1]) / 2
}
righe <- function(M) switch(p$stimatore, media = rowMeans(M), mediana = mediane(M),
                            geometrica = exp(rowMeans(log(M))))
limiti <- function(seme) {
  set.seed(seme)
  ra <- righe(matrix(sample(a, p$repliche * length(a), TRUE), p$repliche))
  rb <- righe(matrix(sample(b, p$repliche * length(b), TRUE), p$repliche))
  quantile(rb / ra, c(0.025, 0.975), names = FALSE)
}
L <- t(sapply(p$seed + 0:19, limiti))
metrics <- metric(
  "Righe ricevute" = nrow(observations),
  "Righe fuori dominio" = sum(!valido),
  "Campioni con più righe" = sum(table(d$id) > 1),
  "Valori usati nel gruppo prima" = length(a),
  "Valori usati nel gruppo dopo" = length(b),
  "Rapporto dopo/prima nell’universo scelto" = f(U$rapporto[k]),
  "Universi esaminati" = nrow(U),
  "Rapporto minimo fra gli universi" = f(min(U$rapporto)),
  "Rapporto massimo fra gli universi" = f(max(U$rapporto)),
  "Universi con rapporto maggiore di 1 [%]" = f(100 * mean(U$rapporto > 1)),
  "Universi compatibili con il valore archiviato" = sum(U$compatibile),
  "Universo scelto compatibile" = if (U$compatibile[k]) "sì" else "no",
  "Limite inferiore al 95%" = f(L[1, 1]),
  "Limite superiore al 95%" = f(L[1, 2]),
  "Deviazione standard del limite inferiore fra 20 semi" = f(sd(L[, 1]), 2),
  "Deviazione standard del limite superiore fra 20 semi" = f(sd(L[, 2]), 2)
)
data <- transform(U, rapporto = round(rapporto, 4))

# Curva delle specificazioni con il valore archiviato; pannello delle scelte di ogni universo nello stesso
# ordine; limiti dell'intervallo bootstrap ottenuti con 20 semi diversi.
U$ordine <- rank(U$rapporto, ties.method = "first")
U$stato <- ifelse(seq_len(nrow(U)) == k, "Universo scelto",
                  ifelse(U$compatibile, "Compatibile con l’archivio", "Altro universo"))
g1 <- ggplot(U, aes(ordine, rapporto, colour = stato)) +
  geom_hline(yintercept = 1, colour = "grey60") +
  geom_hline(yintercept = archiviato, linetype = "dashed", colour = col_geo[2]) +
  geom_point(size = 2.4) +
  scale_colour_manual(values = c("Altro universo" = "grey60", "Compatibile con l’archivio" = col_geo[2],
                                 "Universo scelto" = "#122D3B")) +
  labs(title = "Curva delle specificazioni",
       subtitle = "36 universi in ordine di rapporto · tratteggio: valore archiviato",
       x = "Universo", y = "Rapporto dopo/prima", colour = NULL)
voci <- c(ripetute = "Righe ripetute", anomali = "Anomali", qualita = "Qualità", stimatore = "Stimatore")
scelte <- do.call(rbind, lapply(names(voci), function(v)
  data.frame(ordine = U$ordine, voce = paste0(voci[[v]], ": ", U[[v]]), scelto = seq_len(nrow(U)) == k)))
scelte$voce <- factor(scelte$voce, levels = rev(unique(scelte$voce)))
g2 <- ggplot(scelte, aes(ordine, voce, colour = scelto)) + geom_point(shape = 15, size = 2.2) +
  scale_colour_manual(values = c("FALSE" = "grey60", "TRUE" = "#122D3B"), guide = "none") +
  labs(title = "Scelte di ogni universo",
       subtitle = "Stesso ordine della curva · in scuro l’universo scelto", x = "Universo", y = NULL)
semi <- data.frame(seme = rep(p$seed + 0:19, 2), limite = c(L[, 1], L[, 2]),
                   tipo = rep(c("Inferiore", "Superiore"), each = 20))
g3 <- ggplot(semi, aes(seme, limite, colour = tipo)) +
  geom_hline(yintercept = U$rapporto[k], colour = "grey50") + geom_point(size = 2) +
  scale_colour_manual(values = col_geo[1:2]) +
  labs(title = "Limiti al 95% con 20 semi",
       subtitle = paste(p$repliche, "repliche per seme · linea: rapporto stimato"),
       x = "Seme", y = "Rapporto dopo/prima", colour = "Limite")
plots <- list(g1, g2, g3)
