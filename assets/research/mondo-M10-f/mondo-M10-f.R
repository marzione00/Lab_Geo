# GeoStat Lab · Prevedere la temperatura superficiale dell’oceano di Cobalto f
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
  # Metodo di previsione
  metodo = "climatologia",
  # Scala della stima
  trasformazione = "nessuna",
  # Mesi tenuti da parte per la verifica
  orizzonte = 24,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Temperatura superficiale del mare alla boa: valori mensili. Le ultime p$orizzonte osservazioni restano da parte come verifica e
# nessun metodo le vede durante la stima.
y <- observations$valore
stopifnot(!anyNA(y), p$trasformazione == "nessuna" || all(y > 0))
h <- p$orizzonte
n <- length(y) - h
tr <- ts(y[1:n], start = c(observations$anno[1], observations$mese[1]), frequency = 12)
verifica <- y[(n + 1):(n + h)]
z <- if (p$trasformazione == "log") log(tr) else tr
torna <- if (p$trasformazione == "log") exp else identity

# Ogni metodo restituisce la previsione centrale e la sua deviazione standard per i passi 1, ..., h,
# nella scala della stima. I quattro riferimenti usano le formule della varianza degli errori dei
# metodi semplici; Holt-Winters e ARIMA ricavano le bande dal modello stimato.
passi <- seq_len(h)
mese <- cycle(z)
prevedi <- function(metodo) {
  T <- length(z)
  switch(metodo,
    climatologia = { media <- tapply(z, mese, mean); r <- z - media[mese]
      list(f = media[(n + passi - 1) %% 12 + 1], s = rep(sd(r) * sqrt(1 + 12 / T), h)) },
    ultimo = list(f = rep(z[T], h), s = sd(diff(z)) * sqrt(passi)),
    stagionale = list(f = z[T - 12 + (passi - 1) %% 12 + 1],
                      s = sd(diff(z, lag = 12)) * sqrt((passi - 1) %/% 12 + 1)),
    deriva = { b <- (z[T] - z[1]) / (T - 1)
      list(f = z[T] + b * passi, s = sd(diff(z) - b) * sqrt(passi * (1 + passi / (T - 1)))) },
    holtwinters = { pr <- predict(HoltWinters(z), h, prediction.interval = TRUE, level = 0.95)
      list(f = as.numeric(pr[, "fit"]), s = as.numeric(pr[, "upr"] - pr[, "fit"]) / qnorm(0.975)) },
    arima = { tendenza <- FALSE
      fit <- arima(z, order = c(1, 0, 0), seasonal = list(order = c(0, 1, 1), period = 12),
                   xreg = if (tendenza) seq_len(T))
      pr <- predict(fit, h, newxreg = if (tendenza) T + passi)
      list(f = as.numeric(pr$pred), s = as.numeric(pr$se)) })
}

# Errori sull'insieme di verifica, nella scala originale: il metodo scelto in dettaglio, tutti i metodi
# per il confronto. Con i logaritmi la previsione riportata è la mediana, exp della previsione centrale.
metodi <- c("climatologia", "ultimo", "stagionale", "deriva", "holtwinters", "arima")
tutti <- lapply(setNames(metodi, metodi), prevedi)
mae <- sapply(tutti, function(m) mean(abs(torna(m$f) - verifica)))
scelto <- tutti[[p$metodo]]
prev <- torna(scelto$f)
basso <- torna(scelto$f - qnorm(0.975) * scelto$s)
alto <- torna(scelto$f + qnorm(0.975) * scelto$s)
errore <- prev - verifica
metrics <- metric(
  "Mesi di stima" = n,
  "MAE [°C]" = f(mae[[p$metodo]]),
  "RMSE [°C]" = f(sqrt(mean(errore^2))),
  "MAE dei primi 3 mesi [°C]" = f(mean(abs(errore[1:3]))),
  "Rapporto con il MAE della climatologia" = f(mae[[p$metodo]] / mae[["climatologia"]]),
  "Copertura dell’intervallo al 95% [%]" = f(100 * mean(verifica >= basso & verifica <= alto)),
  "Previsione centrale più bassa [°C]" = f(min(prev)),
  "Limite inferiore più basso [°C]" = f(min(basso)),
  "Metodo con il MAE minimo" = names(which.min(mae))
)
data <- data.frame(anno = observations$anno[(n + 1):(n + h)], mese = observations$mese[(n + 1):(n + h)],
                   osservato = verifica, previsto = signif(prev, 4), basso = signif(basso, 4),
                   alto = signif(alto, 4))

# Ultimi anni della serie con la previsione e l'intervallo al 95%; MAE di tutti i metodi; errore
# assoluto per passo di previsione del metodo scelto e del riferimento.
tempo <- observations$anno + (observations$mese - 0.5) / 12
vista <- max(1, n - 72):(n + h)
storia <- data.frame(t = tempo[vista], y = y[vista])
fut <- data.frame(t = tempo[(n + 1):(n + h)], prev = prev, basso = basso, alto = alto)
g1 <- ggplot() +
  geom_ribbon(data = fut, aes(t, ymin = basso, ymax = alto), fill = col_geo[2], alpha = 0.18) +
  geom_line(data = storia, aes(t, y), colour = "grey35", linewidth = 0.6) +
  geom_line(data = fut, aes(t, prev), colour = col_geo[2], linewidth = 1) +
  geom_vline(xintercept = tempo[n] + 1 / 24, linetype = "dashed", colour = "grey45") +
  labs(title = "Temperatura superficiale e previsione",
       subtitle = paste("Metodo:", p$metodo, "· banda al 95% · trasformazione:", p$trasformazione),
       x = "Anno", y = "Temperatura [°C]")
confronto <- data.frame(metodo = factor(metodi, levels = metodi[order(mae)]), mae = mae,
                        scelto = ifelse(metodi == p$metodo, "Metodo scelto", "Altri metodi"))
g2 <- ggplot(confronto, aes(mae, metodo, fill = scelto)) + geom_col(width = 0.65) +
  scale_fill_manual(values = c("Metodo scelto" = col_geo[2], "Altri metodi" = col_geo[1])) +
  labs(title = "Errore medio assoluto dei sei metodi", subtitle = paste("Verifica sugli ultimi", h, "mesi"),
       x = "MAE [°C]", y = NULL)
confrontati <- unique(c(p$metodo, "climatologia"))
passo <- do.call(rbind, lapply(confrontati, function(m)
  data.frame(passo = passi, errore = abs(torna(tutti[[m]]$f) - verifica), metodo = m)))
g3 <- ggplot(passo, aes(passo, errore, colour = metodo)) + geom_line(linewidth = 0.9) + geom_point(size = 1.8) +
  scale_colour_manual(values = setNames(col_geo[c(2, 1)][seq_along(confrontati)], confrontati)) +
  labs(title = "Errore assoluto per passo di previsione", subtitle = "Metodo scelto e riferimento",
       x = "Passo [mesi]", y = "Errore assoluto [°C]")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
