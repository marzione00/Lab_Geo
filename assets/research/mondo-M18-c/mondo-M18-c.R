# GeoStat Lab · Le paleocorrenti di un’arenaria fluviale di Zefiro c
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
  # Natura delle misure
  trattamento = "direzionale",
  # Misure analizzate
  campione = "tutti",
  # Rotazione delle misure, per esempio la declinazione magnetica [°]
  declinazione = 0,
  # Seme riproducibile: Il seme determina i 1000 ricampionamenti bootstrap degli intervalli.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Direzioni di immersione delle lamine oblique: azimut in gradi da nord in senso orario, con il verso della corrente. Il controllo della declinazione ruota
# tutte le misure; quello del trattamento sceglie fra direzioni e assi, con gli angoli raddoppiati.
d <- observations
stopifnot(all(c("gruppo", "azimut") %in% names(d)), all(d$azimut >= 0 & d$azimut < 360),
          all(d$gruppo %in% c("inferiore", "superiore")))
k <- if (p$trattamento == "assiale") 2 else 1
giro <- 360 / k
a <- (d$azimut + p$declinazione) %% giro
sel <- switch(p$campione, tutti = rep(TRUE, nrow(d)), g1 = d$gruppo == "inferiore", g2 = d$gruppo == "superiore")
x <- a[sel]

# Statistiche circolari sugli angoli moltiplicati per k: direzione media, lunghezza media del risultante,
# deviazione standard circolare, concentrazione di von Mises e test di Rayleigh; media aritmetica a confronto.
rad <- pi / 180
media_c <- function(v) (atan2(mean(sin(k * v * rad)), mean(cos(k * v * rad))) / rad / k) %% giro
erre <- function(v) sqrt(mean(sin(k * v * rad))^2 + mean(cos(k * v * rad))^2)
scarto <- function(v, m) (v - m + giro / 2) %% giro - giro / 2
kappa <- function(r) {
  if (r < 0.53) return(2 * r + r^3 + 5 * r^5 / 6)
  if (r < 0.85) return(-0.4 + 1.39 * r + 0.43 / (1 - r))
  1 / (r^3 - 4 * r^2 + 3 * r)
}
n <- length(x)
m <- media_c(x)
R <- erre(x)
p_rayleigh <- min(1, exp(sqrt(1 + 4 * n + 4 * (n^2 - (n * R)^2)) - (1 + 2 * n)))
ang <- function(v) f(round(v, 1) %% giro, 4)

# Intervallo bootstrap della direzione media e differenza fra le direzioni medie dei due gruppi, con 1000
# ricampionamenti; gli scarti sono riportati nell'intervallo da −giro/2 a giro/2 prima dei quantili.
B <- 1000
boot <- replicate(B, scarto(media_c(sample(x, n, TRUE)), m))
x1 <- a[d$gruppo == "inferiore"]
x2 <- a[d$gruppo == "superiore"]
diff12 <- scarto(media_c(x2), media_c(x1))
boot12 <- replicate(B, scarto(media_c(sample(x2, length(x2), TRUE)), media_c(sample(x1, length(x1), TRUE))))
ci <- quantile(boot, c(0.025, 0.975), names = FALSE)
ci12 <- quantile(scarto(boot12, diff12), c(0.025, 0.975), names = FALSE) + diff12
metrics <- metric(
  "Misure" = n,
  "Direzione media circolare [°]" = ang(m),
  "Media aritmetica degli angoli [°]" = ang(mean(x)),
  "Lunghezza media del risultante" = f(R, 2),
  "Deviazione standard circolare [°]" = f(round(sqrt(-2 * log(R)) / rad / k, 1), 4),
  "Concentrazione di von Mises" = f(kappa(R), 2),
  "p del test di Rayleigh" = if (p_rayleigh < 0.001) "< 0.001" else f(p_rayleigh, 2),
  "Limite inferiore al 95% [°]" = ang(m + ci[1]),
  "Limite superiore al 95% [°]" = ang(m + ci[2]),
  "Direzione media di inferiore [°]" = ang(media_c(x1)),
  "Direzione media di superiore [°]" = ang(media_c(x2)),
  "Differenza superiore meno inferiore [°]" = f(round(diff12, 1), 4),
  "Limite inferiore della differenza [°]" = f(round(ci12[1], 1), 4),
  "Limite superiore della differenza [°]" = f(round(ci12[2], 1), 4)
)
data <- data.frame(misura = d$misura, gruppo = d$gruppo, azimut = d$azimut, azimut_ruotato = a,
                   selezionato = sel)

# Diagramma a rosa con direzione circolare e media aritmetica; direzioni dei due gruppi con i vettori medi;
# medie circolare e aritmetica di misure ruotate, riportate al riferimento iniziale.
rosa <- data.frame(ang = if (k == 2) c(x, x + 180) else x)
g1 <- ggplot(rosa, aes(ang)) +
  geom_histogram(breaks = seq(0, 360, 10), fill = col_geo[1], colour = "#F5F6F3", boundary = 0) +
  annotate("segment", x = c(m, m + 180)[seq_len(k)], xend = c(m, m + 180)[seq_len(k)], y = 0,
           yend = R * max(table(cut(rosa$ang, seq(0, 360, 10)))), colour = "#122D3B", linewidth = 1.4) +
  geom_vline(xintercept = mean(x), linetype = "dashed", colour = col_geo[2]) +
  coord_polar(start = 0) + scale_x_continuous(limits = c(0, 360), breaks = seq(0, 315, 45)) +
  labs(title = "Diagramma a rosa",
       subtitle = "Linea scura: direzione media circolare · tratteggio: media aritmetica", x = NULL, y = NULL)
pt <- data.frame(ang = a, r = ifelse(d$gruppo == "inferiore", 1, 1.15), gruppo = d$gruppo)
vm <- data.frame(ang = c(media_c(x1), media_c(x2)), r = c(erre(x1), erre(x2)), gruppo = c("inferiore", "superiore"))
if (k == 2) {
  pt <- rbind(pt, transform(pt, ang = ang + 180))
  vm <- rbind(vm, transform(vm, ang = ang + 180))
}
g2 <- ggplot(pt, aes(ang, r, colour = gruppo)) + geom_point(alpha = 0.6, size = 1.8) +
  geom_segment(data = vm, aes(x = ang, xend = ang, y = 0, yend = r), linewidth = 1.4) +
  scale_colour_manual(values = col_geo[1:2]) + coord_polar(start = 0) +
  scale_x_continuous(limits = c(0, 360), breaks = seq(0, 315, 45)) + scale_y_continuous(limits = c(0, 1.2)) +
  labs(title = "Direzioni dei gruppi", subtitle = "Segmenti: direzione media e lunghezza media del risultante",
       x = NULL, y = NULL)
rot <- seq(-180, 180, 5)
med <- t(sapply(rot, function(r) {
  v <- (x + r) %% giro
  m + scarto(c(media_c(v), mean(v)) - r, m)
}))
rot_d <- data.frame(rotazione = rep(rot, 2), media = c(med[, 1], med[, 2]),
                    tipo = rep(c("Circolare", "Aritmetica"), each = length(rot)))
g3 <- ggplot(rot_d, aes(rotazione, media, colour = tipo)) + geom_line(linewidth = 1) +
  scale_colour_manual(values = c("Circolare" = "#122D3B", "Aritmetica" = col_geo[2])) +
  labs(title = "Medie dopo una rotazione", subtitle = "Misure ruotate, medie riportate al riferimento iniziale",
       x = "Rotazione applicata [°]", y = "Media [°]")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
