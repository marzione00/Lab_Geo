# GeoStat Lab · La granulometria delle dune lineari di Lyra f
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
  # Scala dei valori
  scala = "lineare",
  # Rappresentazione
  geometria = "scatole",
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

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


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
