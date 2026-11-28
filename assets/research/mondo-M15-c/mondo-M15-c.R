# GeoStat Lab · L’acidità delle piogge di Lumen c dopo la chiusura di una fonderia
# Dati sintetici generati dal modello della scena: consultare provenance.json.
# Estrarre il pacchetto; impostare questa cartella come directory di lavoro.
# install.packages("ggplot2")
# Codice: PolyForm Noncommercial 1.0.0, https://polyformproject.org/licenses/noncommercial/1.0.0
# Required Notice: Copyright 2026 Marzio De Corato (https://github.com/marzione00/Lab_Geo)

# GeoStat Lab — funzioni comuni. R >= 4.3; ggplot2 >= 3.4; jsonlite.
suppressPackageStartupMessages(library(ggplot2))
col_geo <- c('#168B9C','#BC5B35','#7054A4','#A17B19','#227864','#64748B')
theme_set(theme_minimal(base_size=17, base_family='sans') + theme(
  plot.background=element_rect(fill='#F5F6F3',colour=NA),
  panel.background=element_rect(fill='#F5F6F3',colour=NA),
  panel.grid.minor=element_blank(),panel.grid.major=element_line(colour='#DCE3E2'),
  plot.title=element_text(size=19,face='bold',colour='#122D3B'),
  plot.subtitle=element_text(size=13,colour='#405560',margin=margin(b=12)),
  axis.text=element_text(size=15,colour='#273E4A'),axis.title=element_text(size=16),
  legend.position='bottom',legend.title=element_blank(),legend.text=element_text(size=14),
  strip.text=element_text(size=15,face='bold'),plot.margin=margin(18,24,18,18)))
metric <- function(...) data.frame(grandezza=names(c(...)),valore=as.character(c(...)),check.names=FALSE)
f <- function(x,d=3) {out<-formatC(x,digits=d,format='fg');out[!is.finite(x)]<-'Non definito';out}
line_plot <- function(d,x='x',y='y',title='',xl=x,yl=y,group=NULL) {
 p<-ggplot(d,aes(x=.data[[x]],y=.data[[y]]))
 if(is.null(group)) p<-p+geom_line(colour=col_geo[1],linewidth=1.05) else p<-p+aes(colour=.data[[group]],group=.data[[group]])+geom_line(linewidth=1)+scale_colour_manual(values=col_geo)
 p+labs(title=title,x=xl,y=yl)
}
point_plot <- function(d,x='x',y='y',title='',xl=x,yl=y,group=NULL) {
 p<-ggplot(d,aes(x=.data[[x]],y=.data[[y]]))
 if(is.null(group))p<-p+geom_point(colour=col_geo[1],size=2.5,alpha=.8) else p<-p+aes(colour=.data[[group]])+geom_point(size=2.7,alpha=.85)+scale_colour_manual(values=col_geo)
 p+labs(title=title,x=xl,y=yl)
}
hist_plot<-function(x,title='',xl='Valore',bins=20)ggplot(data.frame(x=x),aes(x))+geom_histogram(bins=bins,fill=col_geo[1],colour='#F5F6F3')+labs(title=title,x=xl,y='Frequenza')
bar_plot<-function(d,x='gruppo',y='valore',title='',yl='Valore')ggplot(d,aes(x=.data[[x]],y=.data[[y]],fill=.data[[x]]))+geom_col(width=.65)+scale_fill_manual(values=rep(col_geo,length.out=length(unique(d[[x]])) ))+guides(fill='none')+labs(title=title,x=NULL,y=yl)
map_plot<-function(d,z='z',title='',xl='Est [km]',yl='Nord [km]')ggplot(d,aes(x,y,fill=.data[[z]]))+geom_raster()+coord_equal()+scale_fill_gradientn(colours=c('#153F56','#298C9C','#B8CDB2','#F1D889','#AD542F'))+labs(title=title,x=xl,y=yl)
acf_data<-function(x,lag=20){a<-acf(x,lag.max=min(lag,length(x)-1),plot=FALSE);data.frame(x=as.vector(a$lag)[-1],y=as.vector(a$acf)[-1])}
# AR(1), distribuzione marginale stazionaria N(0, 1).
ar_series<-function(n,rho){x<-numeric(n);x[1]<-rnorm(1);for(i in 2:n)x[i]<-rho*x[i-1]+sqrt(1-rho^2)*rnorm(1);x}
# Distanze euclidee in unità metriche già dichiarate; nessuna conversione implicita di CRS.
dist_cross<-function(a,b)sqrt(outer(a[,1],b[,1],'-')^2+outer(a[,2],b[,2],'-')^2)
# Predittore IDW: i punti coincidenti ricevono esattamente il valore osservato.
idw<-function(xy,z,new,power=2){dd<-dist_cross(new,xy);apply(dd,1,function(d)if(any(d<1e-10))mean(z[d<1e-10])else weighted.mean(z,d^(-power)))}
# CART didattico binario: divisioni assiali che minimizzano l'impurità di Gini.
cart_fit<-function(x,y,depth=2,minleaf=4){
 node<-list(p=mean(y),n=length(y));if(depth<1||length(unique(y))<2||length(y)<2*minleaf)return(node)
 best<-Inf
 for(j in seq_len(ncol(x))){v<-sort(unique(x[,j])); if(length(v)<2)next
  for(cut in (head(v,-1)+tail(v,-1))/2){left<-x[,j]<=cut;nl<-sum(left);nr<-sum(!left);if(min(nl,nr)<minleaf)next
   score<-nl*mean(y[left])*(1-mean(y[left]))+nr*mean(y[!left])*(1-mean(y[!left]))
   if(score<best){best<-score;node$j<-j;node$cut<-cut;split<-left}
  }
 }
 if(is.finite(best)){node$left<-cart_fit(x[split,,drop=FALSE],y[split],depth-1,minleaf);node$right<-cart_fit(x[!split,,drop=FALSE],y[!split],depth-1,minleaf)};node
}
cart_predict<-function(tree,x)apply(x,1,function(row){t<-tree;while(!is.null(t$j))t<-if(row[t$j]<=t$cut)t$left else t$right;t$p})

p <- list(
  # Righe ripetute dello stesso campione
  ripetute = "tutte",
  # Valori anomali
  anomali = "conservati",
  # Qualità delle misure
  qualita = "tutte",
  # Stimatore di ciascun gruppo
  stimatore = "media",
  # Repliche bootstrap per seme
  repliche = 200,
  # Tolleranza relativa per il valore archiviato [%]
  tolleranza = 1,
  # Seme riproducibile: Il seme è il primo dei 20 semi consecutivi con cui si ripete il bootstrap.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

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


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
