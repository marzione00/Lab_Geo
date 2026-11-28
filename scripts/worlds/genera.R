# Campioni sintetici delle indagini dei mondi complementari.
# Legge scripts/worlds/scenari.json (prodotto da compose.py) e, per ogni mondo, chiama il generatore del modulo
# ospite definito in scripts/worlds/generatori.R con il seme dichiarato nello scenario. Scrive
# assets/research/mondo-<id>/data.csv e provenance.json (impronta SHA-256 con il pacchetto digest).
# Uso: Rscript scripts/worlds/genera.R [filtro sugli identificatori dei mondi]
suppressPackageStartupMessages(library(jsonlite))
source('scripts/worlds/generatori.R')
args <- commandArgs(TRUE)
scenari <- fromJSON('scripts/worlds/scenari.json', simplifyVector = FALSE)
if (length(args)) scenari <- scenari[grepl(args[1], names(scenari))]
for (wid in names(scenari)) {
  s <- scenari[[wid]]
  set.seed(s$seed)
  d <- generatori[[s$module]](s$gen)
  stopifnot(is.data.frame(d), ncol(d) == length(s$columns), nrow(d) > 20, nrow(d) <= 10000)
  names(d) <- names(s$columns)
  dir <- file.path('assets/research', paste0('mondo-', wid))
  dir.create(dir, showWarnings = FALSE, recursive = TRUE)
  file <- file.path(dir, 'data.csv')
  write.csv(d, file, row.names = FALSE, na = '')
  provenance <- list(
    id = paste0('mondo-', wid), retrievedAt = '2026-11-28T00:00:00Z', synthetic = TRUE,
    generator = 'scripts/worlds/genera.R', model = paste0('scripts/worlds/generatori.R · ', s$module),
    dataFile = 'data.csv', dataSha256 = digest::digest(file = file, algo = 'sha256'), rows = nrow(d), columns = s$columns,
    provider = paste('GeoStat Lab ·', s$planet), dataset = s$dataset,
    parameters = c(s$gen, list(seme = s$seed)), processing = s$processing, limits = s$limits)
  write_json(provenance, file.path(dir, 'provenance.json'), auto_unbox = TRUE, pretty = TRUE, digits = NA)
  cat(wid, nrow(d), 'righe\n')
}
