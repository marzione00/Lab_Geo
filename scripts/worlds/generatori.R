# Generatori dei campioni sintetici, uno per modulo ospite. Ogni funzione riceve i parametri dello scenario
# (scripts/worlds/spec/<modulo>.py, campo gen) e restituisce le colonne nell'ordine dichiarato dallo scenario.
# Il seme è impostato da genera.R prima della chiamata.
generatori <- list()

# M07 · Leggi di potenza: y = a x^b moltiplicato per un errore lognormale; x log-uniforme fra xmin e xmax.
# Opzioni: oltre la soglia 'rottura' l'esponente diventa b2; una frazione 'corte' di osservazioni è ridotta di
# un fattore 10^U(-ridmax, -ridmin), come le colate limitate dal volume eruttato.
generatori$M07 <- function(g) {
  x <- 10^runif(g$n, log10(g$xmin), log10(g$xmax))
  y <- g$a * x^g$b
  if (!is.null(g$rottura)) {
    alto <- x > g$rottura
    y[alto] <- g$a * g$rottura^g$b * (x[alto] / g$rottura)^g$b2
  }
  y <- y * 10^rnorm(g$n, 0, g$sigma)
  if (!is.null(g$corte)) {
    k <- sample(g$n, round(g$corte * g$n))
    y[k] <- y[k] * 10^(-runif(length(k), g$ridmin, g$ridmax))
  }
  o <- order(x)
  data.frame(id = seq_len(g$n), x = signif(x[o], 3), y = signif(y[o], 3))
}

# T00 · Profili campionati finemente: 201 punti equispaziati fra x0 e x1. 'forma' sceglie la funzione:
# sezione (profondità e velocità di un alveo), irradianza (giornata con nubi), carbonio (suolo con orizzonte
# organico), paleoalveo (base di due canali annidati, con spigoli). 'rumore' è l'errore di misura relativo.
generatori$T00 <- function(g) {
  x <- seq(g$x0, g$x1, length.out = 201)
  u <- (x - g$x0) / (g$x1 - g$x0)
  e <- function() 1 + rnorm(length(x), 0, g$rumore)
  if (g$forma == 'sezione') {
    d <- g$hmax * 4 * u * (1 - u) * (1 + 0.18 * sin(2 * pi * u))
    v <- g$vmax * (d / max(d))^(2 / 3)
    return(data.frame(x = round(x, 2), d = round(pmax(d * e(), 0), 3), v = round(pmax(v * e(), 0), 3)))
  }
  if (g$forma == 'irradianza') {
    s <- pmax(sin(pi * u), 0)^1.25
    nubi <- 1 - Reduce(`+`, lapply(seq_along(g$nubi_t), function(i)
      g$nubi_a[[i]] * exp(-0.5 * ((x - g$nubi_t[[i]]) / g$nubi_w[[i]])^2)))
    y <- g$picco * s * pmax(nubi, 0.05)
    return(data.frame(x = round(x, 3), y = round(pmax(y * e(), 0), 1)))
  }
  if (g$forma == 'carbonio') {
    organico <- g$top / (1 + exp((x - g$spessore_o) / 0.6))
    y <- organico + g$c0 * exp(-x / g$scala) + g$fondo
    return(data.frame(x = round(x, 2), y = round(y * e(), 2)))
  }
  if (g$forma == 'paleoalveo') {
    canale <- function(a, b, h) ifelse(x > a & x < b, h * (1 - ((2 * x - a - b) / (b - a))^2), 0)
    y <- canale(g$a1, g$b1, g$h1) + canale(g$a2, g$b2, g$h2)
    return(data.frame(x = round(x, 2), y = round(y * e(), 3)))
  }
  stop('forma sconosciuta')
}

# M01 · Taratura di uno strumento: standard con valore di riferimento e campioni incogniti, ciascuno letto
# 'repliche' volte. Lettura = a + b · valore vero + errore normale con deviazione standard s0 + s1 · valore vero.
generatori$M01 <- function(g) {
  lettura <- function(v) g$a + g$b * v + rnorm(length(v), 0, g$s0 + g$s1 * v)
  std <- expand.grid(replica = seq_len(g$repliche), k = seq_along(g$riferimenti))
  std$v <- unlist(g$riferimenti)[std$k]
  cmp <- expand.grid(replica = seq_len(g$repliche), k = seq_along(g$campioni))
  cmp$v <- unlist(g$campioni)[cmp$k]
  data.frame(
    tipo = c(rep('standard', nrow(std)), rep('campione', nrow(cmp))),
    codice = c(unlist(g$nomi_standard)[std$k], unlist(g$nomi_campioni)[cmp$k]),
    riferimento = c(std$v, rep(NA, nrow(cmp))),
    replica = c(std$replica, cmp$replica),
    lettura = round(c(lettura(std$v), lettura(cmp$v)), g$cifre))
}

# M02 · Registro grezzo di più stazioni: valori giornalieri (o a passo 'passo' giorni) con livello medio,
# stagionalità e rumore autocorrelato; una finestra di date in cui una stazione registra in un'altra unità
# (funzione inversa della conversione), codici di dato mancante e righe trasmesse due volte.
generatori$M02 <- function(g) {
  date <- seq(as.Date(g$inizio), by = g$passo, length.out = g$n)
  righe <- list()
  for (i in seq_along(g$stazioni)) {
    t <- seq_along(date)
    stag <- g$ampiezza[[i]] * sin(2 * pi * (as.numeric(date - date[1]) / 365.25 + g$fase))
    rumore <- as.numeric(stats::filter(rnorm(g$n, 0, g$rumore[[i]]), g$rho, method = 'recursive'))
    v <- g$livello[[i]] + stag + rumore
    if (identical(g$tipo, 'pioggia')) {
      piove <- runif(g$n) < g$prob[[i]]
      v <- ifelse(piove, rgamma(g$n, shape = 0.8, scale = g$livello[[i]] / 0.8), 0)
    }
    v <- pmax(v, g$minimo)
    u <- rep(g$unita, g$n)
    if (i == g$stazione_altra) {
      k <- t >= g$da & t <= g$a
      v[k] <- eval(parse(text = g$inversa))(v[k])
      u[k] <- g$unita_altra
    }
    righe[[i]] <- data.frame(stazione = g$stazioni[[i]], data = as.character(date), valore = round(v, g$cifre), unita = u)
  }
  d <- do.call(rbind, righe)
  d$valore[runif(nrow(d)) < g$mancanti] <- g$sentinella
  doppie <- d[sample(nrow(d), round(g$doppie * nrow(d))), ]
  d <- rbind(d, doppie)
  d[order(d$stazione, d$data), ]
}

# M03 · Valori positivi per gruppi: lognormali con mediana e deviazione standard in log10 propria di ogni
# gruppo; una frazione 'estremi' di valori è moltiplicata per 10^U(0,5, 1,2), come i punti caldi locali.
generatori$M03 <- function(g) {
  righe <- lapply(seq_along(g$gruppi), function(i) {
    v <- 10^rnorm(g$n[[i]], log10(g$mediane[[i]]), g$sd[[i]])
    k <- runif(g$n[[i]]) < g$estremi
    v[k] <- v[k] * 10^runif(sum(k), 0.5, 1.2)
    data.frame(gruppo = g$gruppi[[i]], valore = signif(v, 3))
  })
  d <- do.call(rbind, righe)
  d <- d[sample(nrow(d)), ]
  data.frame(campione = sprintf('%s%03d', g$prefisso, seq_len(nrow(d))), gruppo = d$gruppo, valore = d$valore)
}

# M04 · Istanti di eventi in un periodo di osservazione lungo 'durata'. 'processo' = weibull (intervalli di
# Weibull con forma e scala), poisson (tasso costante), mista (tasso di fondo più un periodo a tasso
# aumentato, come uno sciame meteorico fra 'da' e 'a').
generatori$M04 <- function(g) {
  if (g$processo == 'weibull') {
    t <- cumsum(rweibull(round(3 * g$durata / g$scala), g$forma, g$scala))
  } else if (g$processo == 'poisson') {
    t <- sort(runif(rpois(1, g$tasso * g$durata), 0, g$durata))
  } else {
    t <- sort(c(runif(rpois(1, g$tasso * g$durata), 0, g$durata),
                runif(rpois(1, g$tasso2 * (g$a - g$da)), g$da, g$a)))
  }
  t <- t[t < g$durata]
  data.frame(evento = seq_along(t), tempo = round(t, g$cifre))
}

# M05 · Una grandezza misurata N volte, in ordine casuale. 'forma' = lognormale (mediana e deviazione
# standard in log10), pin (normale più una coda di valori grandi), venti (normale più una frazione di
# misure sbagliate spostate di un valore uniforme, di segno casuale oppure fissato da 'segno').
generatori$M05 <- function(g) {
  v <- switch(g$forma,
    lognormale = 10^rnorm(g$N, log10(g$mediana), g$sd),
    pin = c(rnorm(round(g$N * (1 - g$coda)), g$media, g$sd), rexp(round(g$N * g$coda), 1 / g$scala_coda)),
    venti = {
      v <- rnorm(g$N, g$media, g$sd)
      k <- runif(g$N) < g$errati
      segni <- if (is.null(g$segno)) sample(c(-1, 1), sum(k), TRUE) else rep(g$segno, sum(k))
      v[k] <- v[k] + segni * runif(sum(k), g$salto_min, g$salto_max)
      v
    })
  v <- sample(v)
  data.frame(misura = seq_along(v), valore = round(v, g$cifre))
}

# M06 · Due gruppi. 'disegno' = indipendente (gruppo A e B con media, deviazione standard, numerosità e una
# frazione 'bassi' di valori di B spostati verso il basso) oppure appaiato (siti misurati con due metodi: il
# secondo legge 'fattore' volte il primo, e nei siti 'speciali' legge 'fattore2' volte).
generatori$M06 <- function(g) {
  if (g$disegno == 'indipendente') {
    a <- rnorm(g$n, g$media_a, g$sd_a)
    b <- rnorm(g$n, g$media_b, g$sd_b)
    k <- runif(g$n) < g$bassi
    b[k] <- b[k] - runif(sum(k), g$salto_min, g$salto_max)
    d <- data.frame(campione = sprintf('%s%02d', rep(c('A', 'B'), each = g$n), rep(seq_len(g$n), 2)),
                    gruppo = rep(c(g$nome_a, g$nome_b), each = g$n), valore = round(pmax(c(a, b), g$minimo), g$cifre))
    return(d[sample(nrow(d)), ])
  }
  vero <- 10^rnorm(g$n, log10(g$mediana), g$sd_log)
  speciale <- seq_len(g$n) %in% sample(g$n, round(g$speciali * g$n))
  a <- vero + rnorm(g$n, 0, g$errore_a)
  b <- vero * ifelse(speciale, g$fattore2, g$fattore) + rnorm(g$n, 0, g$errore_b)
  data.frame(sito = rep(sprintf('S%02d', seq_len(g$n)), 2), metodo = rep(c(g$nome_a, g$nome_b), each = g$n),
             valore = round(c(a, b), g$cifre))
}

# M08 · Campioni descritti da più variabili, con la classe assegnata sul terreno. Ogni campione ha una posizione
# g lungo un gradiente latente (normale con media 'centro' e deviazione standard 'sd_g' del proprio gruppo) e un
# secondo fattore h, normale standard e indipendente dal gruppo. Variabile j = a + b g + c h + scarto di gruppo
# + errore normale con deviazione standard s; le variabili con log = TRUE sono 10 elevato a questo valore.
# Una frazione 'anomali' di campioni riceve uno spostamento uniforme fra 'salto_min' e 'salto_max' sul fattore
# h, come i sedimenti a valle di una miniera abbandonata.
generatori$M08 <- function(g) {
  ng <- unlist(g$n)
  k <- rep(seq_along(ng), ng)
  pos <- rnorm(length(k), unlist(g$centro)[k], unlist(g$sd_g)[k])
  h <- rnorm(length(k))
  if (!is.null(g$anomali)) {
    a <- runif(length(k)) < g$anomali
    h[a] <- h[a] + runif(sum(a), g$salto_min, g$salto_max)
  }
  cols <- lapply(g$variabili, function(v) {
    x <- v$a + v$b * pos + v$c * h + rnorm(length(k), 0, v$s)
    if (!is.null(v$gruppo)) x <- x + unlist(v$gruppo)[k]
    if (isTRUE(v$log)) signif(10^x, v$cifre) else round(x, v$cifre)
  })
  names(cols) <- vapply(g$variabili, function(v) v$nome, '')
  d <- data.frame(classe = unlist(g$gruppi)[k], cols, check.names = FALSE)
  d <- d[sample(nrow(d)), ]
  data.frame(campione = sprintf('%s%02d', g$prefisso, seq_len(nrow(d))), d, check.names = FALSE, row.names = NULL)
}

# M09 · Serie regolare con 'frequenza' valori per anno per 'anni' anni a partire da 'inizio': livello, pendenza
# per anno, un evento documentato al tempo 'evento_t' (salto di ampiezza 'evento_d' oppure variazione della
# pendenza di 'evento_d' per anno), ciclo annuale con ampiezza A1 (crescente del fattore 1 + crescita nel periodo)
# e massimo alla frazione d'anno 'fase', armonica semestrale A2, rumore AR(1) con coefficiente phi e rumore bianco.
generatori$M09 <- function(g) {
  n <- g$frequenza * g$anni
  t <- g$inizio + (seq_len(n) - 1) / g$frequenza
  u <- t - g$inizio
  ampiezza <- g$A1 * (1 + g$crescita * u / g$anni)
  y <- g$livello + g$pendenza * u + ampiezza * cos(2 * pi * (u - g$fase)) + g$A2 * cos(4 * pi * (u - g$fase))
  y <- y + if (g$evento == 'salto') g$evento_d * (t >= g$evento_t) else g$evento_d * pmax(t - g$evento_t, 0)
  y <- y + as.numeric(stats::filter(rnorm(n, 0, g$sd_ar), g$phi, method = 'recursive')) + rnorm(n, 0, g$sd_bianco)
  anno <- floor(t + 1e-9)
  passo <- round((t - anno) * g$frequenza)
  data <- if (g$frequenza == 12) as.Date(sprintf('%d-%02d-15', anno, passo + 1)) else
    as.Date(sprintf('%d-01-01', anno)) + 7 * passo + 3
  data.frame(data = format(data), anno_decimale = round(t, 4), valore = round(y, g$cifre))
}

# M10 · Serie mensile per 'anni' anni dal gennaio di 'inizio': livello più pendenza per anno, ciclo annuale
# (ampiezza A1, armonica A2, massimo alla frazione d'anno 'fase'), anomalie AR(1) con coefficiente phi e rumore
# bianco. Con scala = 'log' la somma descrive log10 del valore, che risulta positivo e asimmetrico.
generatori$M10 <- function(g) {
  n <- 12 * g$anni
  u <- (seq_len(n) - 1) / 12
  x <- g$livello + g$pendenza * u + g$A1 * cos(2 * pi * (u - g$fase)) + g$A2 * cos(4 * pi * (u - g$fase))
  x <- x + as.numeric(stats::filter(rnorm(n, 0, g$sd_ar), g$phi, method = 'recursive')) + rnorm(n, 0, g$sd_bianco)
  y <- if (g$scala == 'log') signif(10^x, g$cifre) else round(x, g$cifre)
  data.frame(anno = g$inizio + (seq_len(n) - 1) %/% 12, mese = (seq_len(n) - 1) %% 12 + 1, valore = y)
}

# M11 · Campo spaziale gaussiano con covarianza esponenziale (varianza 'soglia_c', range pratico 'range'), pepita,
# tendenza lineare tx, ty per unità di lunghezza e media. Siti uniformi in un quadrato di lato 'lato', oppure a
# grappoli: 'n_cluster' centri uniformi con 'per_cluster' siti a distanza normale 'sd_cluster' dal centro.
# Con scala = 'log' il valore è exp del campo.
generatori$M11 <- function(g) {
  if (g$disposizione == 'cluster') {
    k <- rep(seq_len(g$n_cluster), each = g$per_cluster)
    cx <- runif(g$n_cluster, 0, g$lato)
    cy <- runif(g$n_cluster, 0, g$lato)
    x <- pmin(pmax(cx[k] + rnorm(length(k), 0, g$sd_cluster), 0), g$lato)
    y <- pmin(pmax(cy[k] + rnorm(length(k), 0, g$sd_cluster), 0), g$lato)
  } else {
    x <- runif(g$n, 0, g$lato)
    y <- runif(g$n, 0, g$lato)
  }
  x <- round(x, g$cifre_xy)
  y <- round(y, g$cifre_xy)
  D <- as.matrix(dist(cbind(x, y)))
  L <- t(chol(g$soglia_c * exp(-3 * D / g$range) + diag(1e-9, length(x))))
  v <- g$media + g$tx * x + g$ty * y + as.vector(L %*% rnorm(length(x))) + rnorm(length(x), 0, sqrt(g$pepita))
  if (g$scala == 'log') v <- exp(v)
  data.frame(sito = sprintf('%s%03d', g$prefisso, seq_along(x)), x = x, y = y, valore = signif(v, g$cifre))
}

# M12 · Griglie raster di nr righe e nc colonne, scritte riga per riga. 'tipo' = dem: quota = livello + pendenza
# regionale + somma, per ogni zona, di un campo gaussiano lisciato con nucleo di deviazione standard L celle e
# ampiezza A, attivo nella zona con una transizione graduale; le zone sono una banda verticale ('bordo') oppure
# un disco centrale ('raggio'), con un rialzo 'rialzo' del disco. 'tipo' = bande: griglia latitudine-longitudine;
# riflettanza nel continuo e nella banda del metano con zone chiare e bande scure alternate in latitudine e una
# foschia polare oltre 'polo' gradi; area della cella proporzionale al coseno della latitudine.
generatori$M12 <- function(g) {
  liscia <- function(nr, nc, L) {
    z <- matrix(rnorm(nr * nc), nr, nc)
    kr <- exp(-0.5 * (pmin(0:(nr - 1), nr - 0:(nr - 1)) / L)^2)
    kc <- exp(-0.5 * (pmin(0:(nc - 1), nc - 0:(nc - 1)) / L)^2)
    s <- Re(fft(fft(z) * fft(outer(kr, kc)), inverse = TRUE))
    (s - mean(s)) / sd(s)
  }
  if (g$tipo == 'dem') {
    nr <- g$nr; nc <- g$nc
    r <- row(matrix(0, nr, nc)); c <- col(matrix(0, nr, nc))
    peso <- if (!is.null(g$raggio)) 1 / (1 + exp((sqrt((r - nr / 2)^2 + (c - nc / 2)^2) - g$raggio) / 2)) else
      1 / (1 + exp(-(c - g$bordo) / 2))
    q <- g$livello + g$pendenza_reg * (c - 1) * g$passo +
      (1 - peso) * g$A[[1]] * liscia(nr, nc, g$L[[1]]) + peso * (g$A[[2]] * liscia(nr, nc, g$L[[2]]) + g$rialzo)
    zona <- ifelse(peso > 0.5, g$zone[[2]], g$zone[[1]])
    return(data.frame(riga = as.vector(t(r)), colonna = as.vector(t(c)), x = round((as.vector(t(c)) - 0.5) * g$passo, 1),
                      y = round((nr - as.vector(t(r)) + 0.5) * g$passo, 1), zona = as.vector(t(zona)),
                      area = g$passo^2, quota = round(as.vector(t(q)), 1)))
  }
  lat <- seq(g$lat_max, -g$lat_max, by = -g$passo)
  lon <- seq(0, 360 - g$passo, by = g$passo)
  nr <- length(lat); nc <- length(lon)
  L <- matrix(lat, nr, nc)
  chiara <- sin(2 * pi * L / g$periodo) > 0
  polare <- abs(L) > g$polo
  cont <- g$cont[[1]] + g$cont[[2]] * chiara + 0.03 * liscia(nr, nc, 2)
  met <- g$met[[1]] + g$met[[2]] * chiara + g$met[[3]] * polare + 0.015 * liscia(nr, nc, 2)
  zona <- ifelse(polare, g$zone[[3]], ifelse(chiara, g$zone[[1]], g$zone[[2]]))
  data.frame(riga = rep(seq_len(nr), each = nc), colonna = rep(seq_len(nc), nr), x = rep(lon, nr), y = rep(lat, each = nc),
             zona = as.vector(t(zona)), area = round(rep(cos(lat * pi / 180), each = nc), 4),
             continuo = round(as.vector(t(cont)), 4), metano = round(as.vector(t(met)), 4))
}

# M13 · Archivio sedimentario: curva età-profondità vera, lineare a tratti fra i nodi (nodi_prof, nodi_eta).
# Le ancore hanno età vera più un errore normale con la loro deviazione standard; l'ancora 'anomala' riceve uno
# scarto aggiuntivo 'scarto', come una datazione su materiale rimaneggiato. I campioni del proxy, ogni 'passo'
# unità di profondità, seguono una sinusoide nel tempo vero più un evento (età fra evento[1] ed evento[2],
# variazione 'salto') e un rumore normale.
generatori$M13 <- function(g) {
  vera <- function(z) approx(unlist(g$nodi_prof), unlist(g$nodi_eta), z)$y
  zp <- unlist(g$ancore_prof)
  sd <- unlist(g$ancore_sd)
  eta <- vera(zp) + rnorm(length(zp), 0, sd)
  if (!is.null(g$anomala)) eta[g$anomala] <- eta[g$anomala] + g$scarto
  zc <- seq(g$passo, max(unlist(g$nodi_prof)), by = g$passo)
  tc <- vera(zc)
  ev <- unlist(g$evento)
  proxy <- g$livello + g$ampiezza * sin(2 * pi * tc / g$periodo) + g$salto * (tc > ev[1] & tc < ev[2]) +
    rnorm(length(zc), 0, g$rumore)
  rbind(
    data.frame(tipo = 'ancora', codice = sprintf('%s-%d', g$prefisso, seq_along(zp)), profondita = zp,
               eta_anni = round(eta / g$arrotonda) * g$arrotonda, sd_anni = sd, proxy = NA),
    data.frame(tipo = 'campione', codice = sprintf('C%03d', seq_along(zc)), profondita = zc, eta_anni = NA,
               sd_anni = NA, proxy = round(proxy, g$cifre)))
}

# M14 · Massimi annuali da una distribuzione GEV con posizione mu, scala s e forma xi (Gumbel per xi = 0),
# estratti per inversione della funzione di ripartizione e arrotondati al multiplo 'arrotonda'.
generatori$M14 <- function(g) {
  y <- -log(runif(g$anni))
  x <- if (g$xi == 0) g$mu - g$s * log(y) else g$mu + g$s / g$xi * (y^(-g$xi) - 1)
  data.frame(anno = g$inizio + seq_len(g$anni) - 1, massimo = round(x / g$arrotonda) * g$arrotonda)
}

# M15 · Riproducibilità: due gruppi di campioni con misure lognormali, giudizio di qualità, valori anomali,
# righe ripetute (rianalisi dei campioni sopra una soglia) e righe fuori dominio. Le colonne di misura
# dipendono dal tipo: rapporto fra due gas, pH, concentrazione semplice, massa e volume.
generatori$M15 <- function(g) {
  parti <- lapply(seq_along(g$gruppi), function(j) {
    n <- g$n[[j]]
    v <- exp(rnorm(n, g$meanlog[[j]], g$sdlog[[j]]))
    q <- ifelse(runif(n) < g$dubbie[[j]], "dubbia", "buona")
    v[q == "dubbia"] <- v[q == "dubbia"] * g$distorsione
    if (g$anomali[[j]] > 0) {
      i <- sample(n, g$anomali[[j]])
      v[i] <- v[i] * g$fattore
    }
    data.frame(id = sprintf("%s%03d", g$prefissi[[j]], seq_len(n)), gruppo = g$gruppi[[j]], qualita = q, valore = v)
  })
  d <- do.call(rbind, parti)
  d$ordine <- seq_len(nrow(d))
  cand <- which(d$valore > g$soglia & d$gruppo %in% unlist(g$ripetuti))
  r <- cand[runif(length(cand)) < g$prob]
  rip <- d[r, ]
  rip$valore <- rip$valore * exp(rnorm(nrow(rip), 0, g$rumore))
  rip$ordine <- r + 0.5
  d <- rbind(d, rip)
  d <- d[order(d$ordine), ]
  N <- nrow(d)
  bad <- sample(which(!duplicated(d$id)), g$invalidi)
  out <- d[c("id", "gruppo", "qualita")]
  if (g$tipo == "rapporto") {
    so2 <- exp(rnorm(N, log(g$so2), 0.35))
    so2[d$qualita == "dubbia"] <- so2[d$qualita == "dubbia"] * g$diluizione
    so2 <- round(so2, 2)
    co2 <- round(d$valore * so2, 1)
    so2[bad] <- 0
    out$co2 <- co2
    out$so2 <- so2
  } else if (g$tipo == "ph") {
    ph <- round(6 - log10(d$valore), 2)
    ph[bad] <- 0
    out$ph <- ph
  } else if (g$tipo == "semplice") {
    x <- round(d$valore, g$cifre)
    x[bad] <- -1
    out$valore <- x
  } else {
    volume <- round(rnorm(N, g$volume, g$volume / 300), 1)
    massa <- round(d$valore * volume, 1)
    volume[bad] <- 0
    out$massa <- massa
    out$volume <- volume
  }
  rownames(out) <- NULL
  out
}

# M16 · Classificazione: siti in un quadrato di lato L km divisi in blocchi; variabili esplicative come campi
# lisci (somme di rilievi gaussiani) più rumore; classe da un modello logistico con un termine spaziale latente.
generatori$M16 <- function(g) {
  n <- g$n
  x <- runif(n, 0, g$lato)
  y <- runif(n, 0, g$lato)
  campo <- function(nb, scala) {
    cx <- runif(nb, -0.2, 1.2) * g$lato
    cy <- runif(nb, -0.2, 1.2) * g$lato
    a <- rnorm(nb)
    z <- rowSums(sapply(seq_len(nb), function(i) a[i] * exp(-((x - cx[i])^2 + (y - cy[i])^2) / (2 * scala^2))))
    (z - mean(z)) / sd(z)
  }
  Z <- sapply(seq_along(g$variabili), function(j) {
    z <- sqrt(1 - g$rumore[[j]]) * campo(g$rilievi, g$scala[[j]]) + sqrt(g$rumore[[j]]) * rnorm(n)
    z / sd(z)
  })
  latente <- campo(g$rilievi, g$scala_latente)
  eta <- g$b0 + drop(Z %*% unlist(g$b)) + g$latente * latente
  classe <- ifelse(runif(n) < plogis(eta), g$classi[[2]], g$classi[[1]])
  out <- data.frame(sito = sprintf("%s%03d", g$prefisso, seq_len(n)), x_km = round(x, 2), y_km = round(y, 2),
                    blocco = 1 + floor(x / (g$lato / g$blocchi)) + g$blocchi * floor(y / (g$lato / g$blocchi)),
                    classe = classe)
  for (j in seq_along(g$variabili)) out[[g$variabili[[j]]]] <- round(g$media[[j]] + g$sd[[j]] * Z[, j], g$cifre[[j]])
  out
}

# M17 · Composizioni: per ogni gruppo log-composizioni normali con un fattore comune (carichi per parte),
# chiusura al totale dichiarato con una variazione lognormale facoltativa, arrotondamento e valori sotto il
# limite di rivelabilità scritti come −limite.
generatori$M17 <- function(g) {
  D <- length(g$parti)
  parti <- lapply(seq_along(g$gruppi), function(j) {
    n <- g$n[[j]]
    f <- rnorm(n)
    L <- sapply(seq_len(D), function(k) g$medie[[j]][[k]] + g$carichi[[k]] * f + g$sdlog[[k]] * rnorm(n))
    X <- exp(L)
    X <- g$totale * exp(rnorm(n, 0, g$tot_sd)) * X / rowSums(X)
    X <- round(X, g$cifre)
    for (k in seq_len(D)) if (g$limiti[[k]] > 0) X[X[, k] < g$limiti[[k]], k] <- -g$limiti[[k]]
    out <- data.frame(campione = sprintf("%s%03d", g$prefissi[[j]], seq_len(n)), gruppo = g$gruppi[[j]])
    cbind(out, setNames(as.data.frame(X), unlist(g$parti)))
  })
  do.call(rbind, parti)
}

# M18 · Direzioni: per ogni gruppo angoli di von Mises (algoritmo di Best e Fisher) con direzione media e
# concentrazione dichiarate; per i dati assiali il campionamento avviene sugli angoli doppi, poi dimezzati.
generatori$M18 <- function(g) {
  rvm <- function(n, mu, kappa) {
    if (kappa < 1e-6) return(runif(n, 0, 2 * pi))
    a <- 1 + sqrt(1 + 4 * kappa^2)
    b <- (a - sqrt(2 * a)) / (2 * kappa)
    r <- (1 + b^2) / (2 * b)
    out <- numeric(n)
    i <- 0
    while (i < n) {
      u <- runif(3)
      z <- cos(pi * u[1])
      f <- (1 + r * z) / (r + z)
      c <- kappa * (r - f)
      if (c * (2 - c) - u[2] > 0 || log(c / u[2]) + 1 - c >= 0) {
        i <- i + 1
        out[i] <- (mu + sign(u[3] - 0.5) * acos(f)) %% (2 * pi)
      }
    }
    out
  }
  k <- if (isTRUE(g$assiale)) 2 else 1
  parti <- lapply(seq_along(g$gruppi), function(j) {
    th <- rvm(g$n[[j]], k * g$media[[j]] * pi / 180, g$kappa[[j]]) / k * 180 / pi
    data.frame(misura = sprintf("%s%03d", g$prefissi[[j]], seq_len(g$n[[j]])), gruppo = g$gruppi[[j]],
               azimut = round(th %% (360 / k)) %% (360 / k))
  })
  do.call(rbind, parti)
}

# M19 · Datazioni: n analisi della stessa età con incertezze relative uniformi fra due limiti, alcune analisi
# spostate di quantità dichiarate (eredità, sbiancamento parziale, perdita di piombo, ringiovanimento) e una
# dispersione aggiuntiva facoltativa; ordine delle righe casuale.
generatori$M19 <- function(g) {
  n <- g$n
  vera <- rep(g$eta, n)
  k <- length(g$scarti)
  if (k) vera[seq_len(k)] <- vera[seq_len(k)] + unlist(g$scarti)
  sig <- vera * runif(n, g$rel[[1]], g$rel[[2]]) / 100
  x <- rnorm(n, vera, sqrt(sig^2 + g$extra^2))
  o <- sample(n)
  data.frame(analisi = sprintf("%s%02d", g$prefisso, seq_len(n)), eta = round(x[o], g$cifre),
             sigma = round(sig[o], g$cifre))
}

# M20 · Conteggi: unità con gruppo binario, esposizione e covariata uniformi fra due limiti (eventualmente
# diversi per il secondo gruppo); media = esposizione × exp(b0 + bx·x + bg·gruppo) × fattore gamma di
# media 1 (forma k, assente se k = 0); conteggi di Poisson con quella media.
generatori$M20 <- function(g) {
  n <- g$n
  gr <- rbinom(n, 1, g$p2)
  e2 <- if (is.null(g$esp2)) g$esp else g$esp2
  esp <- round(ifelse(gr == 1, runif(n, e2[[1]], e2[[2]]), runif(n, g$esp[[1]], g$esp[[2]])), g$cifre_esp)
  x2 <- if (is.null(g$x2)) g$x else g$x2
  x <- round(ifelse(gr == 1, runif(n, x2[[1]], x2[[2]]), runif(n, g$x[[1]], g$x[[2]])), g$cifre_x)
  fr <- if (g$k > 0) rgamma(n, g$k, g$k) else 1
  mu <- esp * exp(g$b0 + g$bx * x + g$bg * gr) * fr
  data.frame(unita = sprintf("%s%03d", g$prefisso, seq_len(n)), conteggio = rpois(n, mu), esposizione = esp, x = x,
             gruppo = ifelse(gr == 1, g$gruppi[[2]], g$gruppi[[1]]))
}

# M21 · Inferenza bayesiana: unità analoghe con parametro estratto da una gamma (tassi, media e forma) o da una
# beta (proporzioni, media e concentrazione), esposizioni o prove uniformi e conteggi di Poisson o binomiali;
# unità locali con un parametro proprio e le esposizioni indicate. Righe in ordine casuale.
generatori$M21 <- function(g) {
  na <- g$n_analoghi
  tasso <- g$tipo == "tasso"
  esp <- round(runif(na, g$esp[[1]], g$esp[[2]]), g$cifre)
  th <- if (tasso) rgamma(na, g$forma, g$forma / g$media) else rbeta(na, g$media * g$conc, (1 - g$media) * g$conc)
  el <- unlist(g$esp_locale)
  y <- c(if (tasso) rpois(na, th * esp) else rbinom(na, esp, th),
         if (tasso) rpois(length(el), g$theta_locale * el) else rbinom(length(el), el, g$theta_locale))
  d <- data.frame(unita = c(sprintf("%s%02d", g$prefisso, seq_len(na)), sprintf("%s%d", g$prefisso_locale, seq_along(el))),
                  eventi = y, prove = c(esp, el), fonte = rep(unlist(g$fonti), c(na, length(el))))
  d[sample(nrow(d)), ]
}
