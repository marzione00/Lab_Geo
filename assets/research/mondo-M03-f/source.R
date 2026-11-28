# Misure di diametro mediano dei granuli per posizione sulla duna: valori positivi distribuiti su più ordini di grandezza.
d <- data.frame(gruppo = factor(observations$posizione, levels = c("interduna", "sopravento", "cresta", "sottovento")), valore = observations$diametro_mm)
stopifnot(all(d$valore > 0), !anyNA(d$gruppo), nlevels(d$gruppo) >= 2)
asimmetria <- function(x) mean((x - mean(x))^3) / sd(x)^3
sintesi <- do.call(rbind, lapply(split(d, d$gruppo), function(s) data.frame(
  gruppo = as.character(s$gruppo[1]), misure = nrow(s), mediana = median(s$valore),
  q1 = unname(quantile(s$valore, 0.25)), q3 = unname(quantile(s$valore, 0.75)),
  asimmetria_lineare = asimmetria(s$valore), asimmetria_log = asimmetria(log10(s$valore)))))

# Test di Kruskal-Wallis sui ranghi: il risultato non dipende dalla scala scelta per il grafico.
kw <- kruskal.test(valore ~ gruppo, data = d)
alta <- which.max(sintesi$mediana)
bassa <- which.min(sintesi$mediana)
relativa <- (sintesi$q3 - sintesi$q1) / sintesi$mediana
omogeneo <- which.min(relativa)
metrics <- metric(
  "Misure" = nrow(d),
  "Gruppi" = nrow(sintesi),
  "Gruppo con la mediana più alta" = sintesi$gruppo[alta],
  "Mediana più alta [mm]" = f(sintesi$mediana[alta]),
  "Gruppo con la mediana più bassa" = sintesi$gruppo[bassa],
  "Mediana più bassa [mm]" = f(sintesi$mediana[bassa]),
  "Rapporto fra le mediane estreme" = f(sintesi$mediana[alta] / sintesi$mediana[bassa]),
  "Gruppo con la dispersione relativa più bassa" = sintesi$gruppo[omogeneo],
  "Scarto interquartile su mediana più basso" = f(relativa[omogeneo], 2),
  "Asimmetria media nella scala lineare" = f(mean(sintesi$asimmetria_lineare), 2),
  "Asimmetria media nella scala logaritmica" = f(mean(sintesi$asimmetria_log), 2),
  "Statistica di Kruskal-Wallis" = f(unname(kw$statistic)),
  "Valore p di Kruskal-Wallis" = format(kw$p.value, digits = 3)
)
data <- sintesi
data[, 3:7] <- round(data[, 3:7], 3)

# Rappresentazione scelta, nella scala scelta, e funzione di ripartizione empirica di ogni gruppo.
logscala <- p$scala == "logaritmica"
colori <- setNames(rep(col_geo, length.out = nlevels(d$gruppo)), levels(d$gruppo))
g1 <- switch(p$geometria,
  scatole = ggplot(d, aes(x = gruppo, y = valore)) + geom_boxplot(fill = col_geo[1], alpha = 0.35, outlier.colour = col_geo[2]),
  punti = ggplot(d, aes(x = gruppo, y = valore)) + geom_jitter(width = 0.18, height = 0, colour = col_geo[1], alpha = 0.6, size = 1.8),
  istogrammi = ggplot(d, aes(x = valore)) + geom_histogram(bins = 25, fill = col_geo[1], colour = NA) + facet_wrap(~gruppo, ncol = 1),
  densita = ggplot(d, aes(x = valore, colour = gruppo)) + geom_density(linewidth = 1) + scale_colour_manual(values = colori))
verticale <- p$geometria %in% c("scatole", "punti")
if (logscala) g1 <- g1 + (if (verticale) scale_y_log10() else scale_x_log10())
g1 <- g1 + labs(title = "Diametro mediano dei granuli per posizione", subtitle = paste("Rappresentazione:", p$geometria, "· scala", p$scala),
                x = if (verticale) NULL else "Diametro mediano [mm]", y = if (verticale) "Diametro mediano [mm]" else "Frequenza")
g2 <- ggplot(d, aes(x = valore, colour = gruppo)) + stat_ecdf(linewidth = 1) +
  scale_colour_manual(values = colori) +
  labs(title = "Funzione di ripartizione empirica", subtitle = "Quota delle misure minori o uguali a ciascun valore",
       x = "Diametro mediano [mm]", y = "Quota cumulata")
if (logscala) g2 <- g2 + scale_x_log10()
plots <- list(g1, g2)
