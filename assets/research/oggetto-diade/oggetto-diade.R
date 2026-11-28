# GeoStat Lab · Periodo ed eclisse nella curva di luce di Diade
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
  # Armoniche della serie di Fourier: Con una armonica il modello è una sinusoide; più armoniche descrivono forme più strette.
  armoniche = 4,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Griglia di frequenze fra 1 e 6 ore di periodo, con passo fine rispetto alla durata delle osservazioni.
durata <- diff(range(observations$tempo_h))
freq <- seq(1 / 6, 1, by = 1 / (10 * durata))
y <- observations$flusso
tss <- sum((y - mean(y))^2)

# Periodogramma dei minimi quadrati: per ogni periodo una serie di Fourier con p$armoniche armoniche.
potenza <- vapply(freq, function(fr) {
  fase <- 2 * pi * fr * observations$tempo_h
  armoniche <- lapply(seq_len(p$armoniche), function(k) cbind(cos(k * fase), sin(k * fase)))
  X <- cbind(1, do.call(cbind, armoniche))
  1 - sum(.lm.fit(X, y)$residuals^2) / tss
}, numeric(1))
periodo <- 1 / freq[which.max(potenza)]

# Curva ripiegata sul periodo stimato e media per classi di fase;
# la fase 0 è il centro della classe con il flusso medio minimo.
fase <- (observations$tempo_h / periodo) %% 1
classi <- cut(fase, seq(0, 1, length.out = 51), include.lowest = TRUE)
media <- tapply(observations$flusso, classi, mean)
minimo <- seq(0.01, 0.99, by = 0.02)[which.min(media)]
fase <- ((fase - minimo + 0.5) %% 1) - 0.5
classi <- cut(fase, seq(-0.5, 0.5, length.out = 51), include.lowest = TRUE)
media <- tapply(observations$flusso, classi, mean)
centri <- seq(-0.49, 0.49, by = 0.02)
fuori <- median(media[abs(centri) > 0.15])
profondita <- 1 - min(media) / fuori
sotto <- centri[media < (fuori + min(media)) / 2]
durata_min <- (max(sotto) - min(sotto) + 0.02) * periodo * 60
data <- data.frame(fase = centri, flusso_medio = as.numeric(media))
metrics <- metric(
  "Misure" = nrow(observations),
  "Periodo stimato [h]" = f(periodo, 4),
  "Frazione di varianza spiegata" = f(max(potenza)),
  "Profondità dell’eclisse" = f(profondita),
  "Durata dell’eclisse a metà profondità [min]" = f(durata_min)
)

# Periodogramma e curva di luce ripiegata con la media per classi di fase.
g1 <- ggplot(data.frame(periodo = 1 / freq, potenza = potenza), aes(x = periodo, y = potenza)) +
  geom_line(colour = col_geo[1]) + geom_vline(xintercept = periodo, linetype = 2, colour = col_geo[2]) +
  labs(title = "Periodogramma dei minimi quadrati",
       subtitle = paste(p$armoniche, "armoniche per ogni periodo di prova"),
       x = "Periodo di prova [ore]", y = "Frazione di varianza spiegata")
g2 <- ggplot(data.frame(fase = fase, flusso = observations$flusso), aes(x = fase, y = flusso)) +
  geom_point(colour = col_geo[1], alpha = 0.45, size = 1.4) +
  geom_line(data = data, aes(x = fase, y = flusso_medio), colour = col_geo[2], linewidth = 1) +
  labs(title = "Curva di luce ripiegata",
       subtitle = paste0("Periodo di ", format(round(periodo, 4), decimal.mark = ","),
                         " ore; linea: media per classi di fase"),
       x = "Fase orbitale (0 = centro dell’eclisse)", y = "Flusso relativo")
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
