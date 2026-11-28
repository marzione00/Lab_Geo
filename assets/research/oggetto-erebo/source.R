# Epoche fino all’anno scelto; posizioni in millisecondi d’arco rispetto a Erebo.
sel <- observations[observations$anno <= p$fine, ]
stopifnot(nrow(sel) >= 8)

# Posizione sul cielo per i sette elementi orbitali (periodo, eccentricità, semiasse,
# inclinazione, nodo, argomento del pericentro, epoca del pericentro):
# equazione di Keplero con il metodo di Newton e costanti di Thiele-Innes.
posizione <- function(el, t) {
  P <- el[1]; e <- el[2]; a <- el[3]; rad <- el[4:6] * pi / 180
  M <- 2 * pi * (t - el[7]) / P
  E <- M
  for (k in 1:40) E <- E - (E - e * sin(E) - M) / (1 - e * cos(E))
  X <- cos(E) - e; Y <- sqrt(1 - e^2) * sin(E)
  ci <- cos(rad[1]); cn <- cos(rad[2]); sn <- sin(rad[2]); cw <- cos(rad[3]); sw <- sin(rad[3])
  cbind(est = a * ((cw * sn + sw * cn * ci) * X + (-sw * sn + cw * cn * ci) * Y),
        nord = a * ((cw * cn - sw * sn * ci) * X + (-sw * cn - cw * sn * ci) * Y))
}
chi2 <- function(el) {
  q <- posizione(el, sel$anno)
  sum(((q[, 1] - sel$est_mas)^2 + (q[, 2] - sel$nord_mas)^2) / sel$errore_mas^2)
}

# Minimi quadrati pesati con vincoli sui parametri, da valori iniziali approssimati;
# la covarianza dei parametri viene dall’inversa della curvatura nel minimo.
# parscale indica la scala di variazione di ciascun parametro: con elementi che si
# determinano a precisioni diverse di cento volte, l’ottimizzatore ne ha bisogno per arrivare al minimo.
inizio <- c(15, 0.8, 110, 130, 220, 60, 2002.5)
basso <- c(10, 0.5, 50, 90, 150, 0, 2000)
alto <- c(25, 0.98, 200, 180, 300, 180, 2006)
scala <- c(0.01, 0.001, 0.1, 0.1, 0.1, 0.1, 0.01)
fit <- optim(inizio, chi2, method = "L-BFGS-B", lower = basso, upper = alto,
             control = list(maxit = 2000, parscale = scala))
cov <- solve(optimHess(fit$par, chi2) / 2)
se <- sqrt(diag(cov))

# Massa dalla terza legge di Keplero: a in UA = a in secondi d’arco per la distanza in parsec.
D <- p$distanza * 1000
aAU <- fit$par[3] / 1000 * D
massa <- aAU^3 / fit$par[1]^2
rel_orbita <- sqrt(9 * (se[3] / fit$par[3])^2 + 4 * (se[1] / fit$par[1])^2 -
                     12 * cov[1, 3] / (fit$par[1] * fit$par[3]))
rel_distanza <- 3 * 0.1 / p$distanza
elementi <- c("periodo_anni", "eccentricita", "semiasse_mas", "inclinazione_gradi",
              "nodo_gradi", "pericentro_gradi", "anno_pericentro")
data <- data.frame(elemento = elementi, stima = fit$par, errore = se)
metrics <- metric(
  "Epoche usate" = nrow(sel),
  "Periodo [anni]" = paste(f(fit$par[1], 5), "±", f(se[1], 2)),
  "Eccentricità" = paste(f(fit$par[2], 4), "±", f(se[2], 2)),
  "Semiasse [mas]" = paste(f(fit$par[3], 5), "±", f(se[3], 2)),
  "Massa [milioni di masse solari]" = f(massa / 1e6, 4),
  "Errore relativo dall’orbita" = f(rel_orbita, 2),
  "Errore relativo da 0,1 kpc di distanza" = f(rel_distanza, 2),
  "Chi quadrato ridotto" = f(fit$value / (2 * nrow(sel) - 7))
)

# Orbita stimata sul cielo (est verso sinistra, come nelle carte celesti) e residui per epoca.
curva <- as.data.frame(posizione(fit$par, seq(fit$par[7], fit$par[7] + fit$par[1], length.out = 400)))
g1 <- ggplot(sel, aes(x = est_mas, y = nord_mas)) +
  geom_path(data = curva, aes(x = est, y = nord), colour = col_geo[2]) +
  geom_point(colour = col_geo[1], size = 2, alpha = 0.75) +
  annotate("point", x = 0, y = 0, shape = 3, size = 4) +
  scale_x_reverse(breaks = seq(-100, 100, 50)) + coord_equal() +
  labs(title = "Orbita della stella attorno a Erebo", subtitle = paste("Epoche fino al", p$fine),
       x = "Est [mas]", y = "Nord [mas]")
pos <- posizione(fit$par, sel$anno)
residui <- data.frame(anno = rep(sel$anno, 2),
                      residuo = c(sel$est_mas - pos[, 1], sel$nord_mas - pos[, 2]) / rep(sel$errore_mas, 2),
                      coordinata = rep(c("Est", "Nord"), each = nrow(sel)))
g2 <- ggplot(residui, aes(x = anno, y = residuo, colour = coordinata)) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_point(size = 1.8) +
  scale_colour_manual(values = col_geo[c(1, 3)]) +
  labs(title = "Residui normalizzati", subtitle = "Residuo diviso per l’errore di ciascuna coordinata",
       x = "Anno", y = "Residuo / errore", colour = NULL)
plots <- list(g1, g2)
