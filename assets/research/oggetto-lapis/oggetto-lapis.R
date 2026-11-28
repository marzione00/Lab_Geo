# GeoStat Lab · Le lacune di Kirkwood in un catalogo di semiassi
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
  # Risonanza con il gigante
  risonanza = "3:1",
  # Semiampiezza della finestra [UA]: Le bande laterali hanno ciascuna la larghezza della finestra.
  finestra = 0.015,
  # Larghezza delle classi [UA]
  larghezza = 0.01,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Posizioni delle risonanze di moto medio con il gigante a 5,2 UA: a = a_G (q/p)^(2/3).
giant <- 5.2
res <- data.frame(risonanza = c("3:1", "5:2", "7:3", "2:1"), p = c(3, 5, 7, 2), q = c(1, 2, 3, 1))
res$a <- giant * (res$q / res$p)^(2 / 3)
a0 <- res$a[res$risonanza == p$risonanza]

# Conteggio nella finestra centrata sulla risonanza e nelle due bande laterali,
# ciascuna larga quanto la finestra; la loro media stima il conteggio senza risonanza.
conta <- function(x, centro, w) {
  dentro <- sum(abs(x - centro) <= w)
  lati <- sum(x >= centro - 3 * w & x < centro - w) + sum(x > centro + w & x <= centro + 3 * w)
  c(osservati = dentro, attesi = lati / 2)
}
tabella <- do.call(rbind, lapply(seq_len(nrow(res)), function(k) {
  sa <- conta(observations$a_UA, res$a[k], p$finestra)
  sr <- conta(observations$r_UA, res$a[k], p$finestra)
  data.frame(risonanza = res$risonanza[k], a_UA = round(res$a[k], 3),
             osservati_a = sa[["osservati"]], attesi_a = sa[["attesi"]],
             p_a = ppois(sa[["osservati"]], sa[["attesi"]]),
             osservati_r = sr[["osservati"]], attesi_r = sr[["attesi"]])
}))
data <- tabella
riga <- tabella[tabella$risonanza == p$risonanza, ]
metrics <- metric(
  "Asteroidi nel catalogo" = nrow(observations),
  "Semiasse della risonanza [UA]" = f(a0, 4),
  "Semiassi nella finestra" = riga$osservati_a,
  "Attesi dalle bande laterali" = f(riga$attesi_a),
  "Probabilità di Poisson di un valore così basso" = format(riga$p_a, digits = 3),
  "Distanze istantanee nella finestra" = riga$osservati_r,
  "Attese dalle bande laterali (distanze)" = f(riga$attesi_r)
)

# Istogrammi con la stessa larghezza delle classi per il semiasse e per la distanza istantanea.
lungo <- rbind(data.frame(valore = observations$a_UA, grandezza = "Semiasse maggiore a"),
               data.frame(valore = observations$r_UA, grandezza = "Distanza istantanea r"))
lungo$grandezza <- factor(lungo$grandezza, levels = c("Semiasse maggiore a", "Distanza istantanea r"))
g1 <- ggplot(lungo, aes(x = valore)) +
  geom_histogram(binwidth = p$larghezza, boundary = 1.9, fill = col_geo[1], colour = NA) +
  geom_vline(data = res, aes(xintercept = a), linetype = 2, colour = col_geo[2]) +
  facet_wrap(~grandezza, ncol = 1) + coord_cartesian(xlim = c(1.9, 4.3)) +
  labs(title = "Semiassi e distanze degli asteroidi di Lapis",
       subtitle = paste0("Classi di ", format(p$larghezza, decimal.mark = ","),
                         " UA; tratteggio: risonanze con il gigante"),
       x = "UA", y = "Asteroidi per classe")

# Ingrandimento della risonanza scelta: finestra centrale ombreggiata e bande laterali.
vicini <- observations[abs(observations$a_UA - a0) <= 4 * p$finestra, ]
g2 <- ggplot(vicini, aes(x = a_UA)) +
  annotate("rect", xmin = a0 - p$finestra, xmax = a0 + p$finestra,
           ymin = -Inf, ymax = Inf, fill = col_geo[2], alpha = 0.12) +
  geom_histogram(binwidth = p$finestra / 4, boundary = a0, fill = col_geo[1], colour = NA) +
  geom_vline(xintercept = a0, linetype = 2, colour = col_geo[2]) +
  labs(title = paste("Risonanza", p$risonanza, "con il gigante"),
       subtitle = paste0("Finestra di semiampiezza ", format(p$finestra, decimal.mark = ","),
                         " UA (ombreggiata) e bande laterali"),
       x = "Semiasse maggiore [UA]", y = "Asteroidi per classe")
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
