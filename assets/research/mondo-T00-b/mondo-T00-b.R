# GeoStat Lab · La portata di un fiume di Aster b da una sezione misurata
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
  # Regola di integrazione
  metodo = "trapezi",
  # Misure conservate
  passo = "5",
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Profilo di la portata per unità di larghezza lungo la distanza dalla sponda: 201 misure equispaziate.
x <- observations$distanza_m
y <- observations$profondita_m * observations$velocita_ms
stopifnot(length(x) == 201, all(abs(diff(diff(x))) < 1e-6 * diff(range(x))))

# Tre regole di integrazione sulle misure conservate, a coppie di intervalli di ampiezza h:
# punto medio (rettangolo largo 2h sul punto centrale), trapezi e Simpson, che le combina.
integra <- function(x, y, metodo) {
  n <- length(x) - 1
  stopifnot(n %% 2 == 0)
  h <- diff(x)
  i <- seq(1, n, by = 2)
  switch(metodo,
    medio = sum(2 * h[i] * y[i + 1]),
    trapezi = sum(h * (y[-1] + y[-length(y)]) / 2),
    simpson = sum(h[i] / 3 * (y[i] + 4 * y[i + 1] + y[i + 2])))
}
passo <- as.integer(p$passo)
idx <- seq(1, length(x), by = passo)
stima <- integra(x[idx], y[idx], p$metodo) * 1
riferimento <- integra(x, y, "simpson") * 1

# Errore relativo per tutti i passi e i tre metodi. L'ordine di convergenza è la pendenza della retta
# fra log(errore) e log(passo) per il metodo scelto, stimata sui passi da quello scelto in su.
passi <- c(1, 2, 4, 5, 10, 20, 25, 50)
err <- expand.grid(passo = passi, metodo = c("medio", "trapezi", "simpson"), stringsAsFactors = FALSE)
err$errore <- mapply(function(k, m) {
  j <- seq(1, length(x), by = k)
  abs(integra(x[j], y[j], m) * 1 - riferimento) / abs(riferimento) * 100
}, err$passo, err$metodo)
e1 <- err$errore[err$passo == passo & err$metodo == p$metodo]
scelti <- err[err$metodo == p$metodo & err$passo >= passo & err$errore > 0, ]
ordine <- if (nrow(scelti) >= 3) unname(coef(lm(log10(errore) ~ log10(passo), data = scelti))[2]) else NA_real_
metrics <- metric(
  "Punti usati" = length(idx),
  "Distanza fra le verticali [m]" = f(passo * diff(x[1:2]), 3),
  "Portata stimata [m³/s]" = f(stima, 4),
  "Riferimento con tutti i punti" = f(riferimento, 4),
  "Errore relativo [%]" = f(e1, 2),
  "Ordine di convergenza stimato" = f(ordine, 2)
)
data <- data.frame(x = x[idx], y = y[idx])
names(data) <- c("distanza_m", "portata_unitaria_m2s")

# Profilo completo con i punti usati e la loro interpolazione; errore relativo contro il passo.
tutti <- data.frame(x = x, y = y)
g1 <- ggplot(tutti, aes(x = x, y = y)) +
  geom_area(data = data.frame(x = x[idx], y = y[idx]), fill = col_geo[1], alpha = 0.18) +
  geom_line(colour = "grey55") +
  geom_point(data = data.frame(x = x[idx], y = y[idx]), colour = col_geo[2], size = 2) +
  labs(title = "Portata per unità di larghezza lungo la sezione", subtitle = paste(length(idx), "punti usati, metodo:", p$metodo),
       x = "Distanza dalla sponda sinistra [m]", y = "Profondità per velocità [m²/s]")
err$h <- err$passo * diff(x[1:2])
g2 <- ggplot(err[err$errore > 0, ], aes(x = h, y = errore, colour = metodo)) +
  geom_line(linewidth = 1) + geom_point(size = 2) +
  geom_point(data = data.frame(h = passo * diff(x[1:2]), errore = e1)[e1 > 0, ], aes(x = h, y = errore),
             inherit.aes = FALSE, shape = 21, size = 5, colour = "black") +
  scale_x_log10() + scale_y_log10() + scale_colour_manual(values = col_geo[1:3]) +
  labs(title = "Errore relativo e passo di campionamento",
       subtitle = "Riferimento: Simpson con tutte le misure; cerchio: scelta corrente",
       x = "Distanza fra le verticali [m]", y = "Errore relativo [%]")
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
