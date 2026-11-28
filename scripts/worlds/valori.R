# Valori di riferimento delle indagini dei mondi: esegue il codice di ciascun progetto con i parametri iniziali
# (v0) e con le varianti dichiarate negli scenari (v1, v2, ...), leggendo scripts/worlds/varianti.json.
# Scrive scripts/worlds/valori.json, che compose.py usa per i numeri delle guide.
# Uso: LC_ALL=C.UTF-8 Rscript scripts/worlds/valori.R [filtro]
suppressPackageStartupMessages(library(jsonlite))
source('R/lab-common.R')
args <- commandArgs(TRUE)
varianti <- fromJSON('scripts/worlds/varianti.json', simplifyVector = FALSE)
out_file <- 'scripts/worlds/valori.json'
valori <- if (file.exists(out_file)) fromJSON(out_file, simplifyVector = FALSE) else list()
ids <- names(varianti)
if (length(args)) ids <- ids[grepl(args[1], ids)]
for (wid in ids) {
  a <- fromJSON(file.path('content', paste0('research-mondo-', wid, '.json')), simplifyVector = FALSE)
  observations <- read.csv(file.path('assets/research', a$id, 'data.csv'), stringsAsFactors = FALSE, check.names = FALSE)
  res <- list()
  for (k in seq_along(varianti[[wid]])) {
    e <- new.env(parent = globalenv())
    e$p <- varianti[[wid]][[k]]
    e$observations <- observations
    set.seed(e$p$seed)
    eval(parse(text = a$code), envir = e)
    res[[paste0('v', k - 1)]] <- as.list(setNames(trimws(e$metrics$valore), e$metrics$grandezza))
  }
  valori[[wid]] <- res
  cat(wid, length(res), 'configurazioni\n')
}
valori <- valori[order(names(valori))]
write_json(valori, out_file, auto_unbox = TRUE, pretty = TRUE)
