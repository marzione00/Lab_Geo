# GeoStat Lab · Concentrazione dei sedimenti e portata dei fiumi di Cassini f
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
  # Scala della regressione
  scala = "logaritmica",
  # Osservazioni influenti
  influenti = "incluse",
  # Portata massima inclusa [m³/s]
  xmax = 600,
  # Portata della previsione [m³/s]
  x0 = 400,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Coppie la portata e la concentrazione dei sedimenti: entrambe positive e distribuite su più ordini di grandezza;
# si conservano le osservazioni fino al valore massimo scelto della portata.
d <- data.frame(x = observations$portata_m3s, y = observations$concentrazione_mgL)
stopifnot(all(d$x > 0), all(d$y > 0))
d <- d[d$x <= p$xmax, ]
stopifnot(nrow(d) >= 10)
logscala <- p$scala == "logaritmica"
d$X <- if (logscala) log10(d$x) else d$x
d$Y <- if (logscala) log10(d$y) else d$y

# Minimi quadrati su tutte le coppie; la distanza di Cook misura quanto ciascuna osservazione
# sposta la retta, e la soglia 4/n segnala quelle influenti.
fit_tutte <- lm(Y ~ X, data = d)
d$cook <- cooks.distance(fit_tutte)
d$influente <- d$cook > 4 / nrow(d)
usate <- if (p$influenti == "escluse") d[!d$influente, ] else d
fit <- lm(Y ~ X, data = usate)
s <- summary(fit)$coefficients

# Previsione con intervallo al 95% nel valore scelto. Nel piano dei logaritmi la retta stima la
# mediana: il fattore di Duan, media di 10 elevato ai residui, la riporta alla media.
nuovo <- data.frame(X = if (logscala) log10(p$x0) else p$x0)
pr <- predict(fit, nuovo, interval = "prediction", level = 0.95)
duan <- if (logscala) mean(10^residuals(fit)) else 1
if (logscala) pr <- 10^pr
metrics <- metric(
  "Osservazioni usate" = nrow(usate),
  "Pendenza" = f(s[2, 1]),
  "Errore standard della pendenza" = f(s[2, 2], 2),
  "R quadro" = f(summary(fit)$r.squared),
  "Osservazioni influenti" = sum(d$influente),
  "Concentrazione prevista [mg/L]" = f(pr[1]),
  "Limite inferiore al 95%" = f(pr[2]),
  "Limite superiore al 95%" = f(pr[3]),
  "Fattore di Duan" = f(duan),
  "Estrapolazione" = if (p$x0 > max(d$x) || p$x0 < min(d$x)) "sì" else "no"
)
data <- data.frame(d[, c("x", "y")], cook = round(d$cook, 4), influente = d$influente)
names(data)[1:2] <- c("portata_m3s", "concentrazione_mgL")

# Dati, retta stimata e banda di previsione nelle unità originali; residui contro valori stimati.
griglia <- data.frame(X = seq(min(d$X), max(d$X), length.out = 200))
banda <- as.data.frame(predict(fit, griglia, interval = "prediction", level = 0.95))
banda$x <- if (logscala) 10^griglia$X else griglia$X
if (logscala) banda[, c("fit", "lwr", "upr")] <- 10^banda[, c("fit", "lwr", "upr")]
d$stato <- ifelse(d$influente, "Influente (Cook > 4/n)", "Regolare")
g1 <- ggplot(d, aes(x = x, y = y)) +
  geom_ribbon(data = banda, aes(x = x, ymin = lwr, ymax = upr), inherit.aes = FALSE,
              fill = col_geo[1], alpha = 0.15) +
  geom_line(data = banda, aes(x = x, y = fit), colour = col_geo[2], linewidth = 1) +
  geom_point(aes(colour = stato), size = 2.4, alpha = 0.85) +
  scale_colour_manual(values = c("Influente (Cook > 4/n)" = col_geo[2], "Regolare" = col_geo[1])) +
  labs(title = "Curva di torbidità dei fiumi di Cassini f", subtitle = paste("Scala", p$scala, "· banda: previsione al 95%"),
       x = "Portata [m³/s]", y = "Sedimenti in sospensione [mg/L]")
if (logscala) g1 <- g1 + scale_x_log10() + scale_y_log10()
usate$stimato <- fitted(fit)
usate$residuo <- residuals(fit)
g2 <- ggplot(usate, aes(x = stimato, y = residuo)) +
  geom_hline(yintercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2.2, alpha = 0.85) +
  labs(title = "Residui del modello", subtitle = if (logscala) "Unità logaritmiche (log10)" else "Unità originali",
       x = "Valore stimato", y = "Residuo")
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
