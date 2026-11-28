# GeoStat Lab · Le esplosioni di un cratere sotto le nubi di Aurin f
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
  # Finestra della previsione [minuti]
  finestra = 10,
  # Tempo trascorso dall’ultimo evento [minuti]
  trascorso = 0,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Istanti degli eventi in minuti dall'inizio dell'osservazione e intervalli fra eventi consecutivi.
t <- sort(observations$tempo)
durata <- 2880
x <- diff(t)
stopifnot(length(x) >= 20, all(x > 0))
cv <- sd(x) / mean(x)

# Esponenziale e Weibull stimate per massima verosimiglianza; la Weibull con forma 1 coincide con
# l'esponenziale. L'AIC confronta i due modelli penalizzando il parametro aggiuntivo; la statistica di
# Kolmogorov-Smirnov è la distanza massima fra la ripartizione empirica e quella esponenziale.
lw <- function(par) -sum(dweibull(x, shape = exp(par[1]), scale = exp(par[2]), log = TRUE))
fw <- optim(c(0, log(mean(x))), lw)
k <- exp(fw$par[1])
s <- exp(fw$par[2])
aic_e <- -2 * sum(dexp(x, 1 / mean(x), log = TRUE)) + 2
aic_w <- 2 * fw$value + 4
xs <- sort(x)
Fx <- pexp(xs, 1 / mean(x))
ks <- max(c(seq_along(xs) / length(xs) - Fx, Fx - (seq_along(xs) - 1) / length(xs)))

# Probabilità di almeno un evento nella finestra w, sapendo che dall'ultimo evento è trascorso t0.
# Per l'esponenziale non dipende da t0; per la Weibull sì. La frequenza osservata usa gli intervalli
# più lunghi di t0 e conta quelli terminati entro t0 + w.
w <- p$finestra
t0 <- p$trascorso
p_esp <- 1 - exp(-w / mean(x))
p_wei <- 1 - exp((t0 / s)^k - ((t0 + w) / s)^k)
lunghi <- x[x > t0]
p_oss <- if (length(lunghi) >= 5) mean(lunghi <= t0 + w) else NA_real_
metrics <- metric(
  "Eventi" = length(t),
  "Tasso medio [eventi per minuto]" = f(length(t) / durata),
  "Intervallo medio [minuti]" = f(mean(x)),
  "Coefficiente di variazione degli intervalli" = f(cv),
  "Forma della Weibull" = f(k),
  "AIC esponenziale meno AIC Weibull" = f(aic_e - aic_w, 3),
  "Statistica di Kolmogorov-Smirnov" = f(ks),
  "Probabilità con l’esponenziale" = f(p_esp),
  "Probabilità con la Weibull" = f(p_wei),
  "Intervalli più lunghi del tempo trascorso" = length(lunghi),
  "Frequenza osservata" = f(p_oss)
)
data <- data.frame(intervallo = seq_along(x), durata = round(x, 4))

# Istogramma degli intervalli con le due densità e funzione di sopravvivenza in scala logaritmica.
griglia <- data.frame(x = seq(min(x), max(x), length.out = 300))
griglia$esponenziale <- dexp(griglia$x, 1 / mean(x))
griglia$weibull <- dweibull(griglia$x, k, s)
dens <- rbind(data.frame(x = griglia$x, y = griglia$esponenziale, modello = "Esponenziale"),
              data.frame(x = griglia$x, y = griglia$weibull, modello = "Weibull"))
g1 <- ggplot(data.frame(x = x), aes(x = x)) +
  geom_histogram(aes(y = after_stat(density)), bins = 30, fill = col_geo[1], alpha = 0.55) +
  geom_line(data = dens, aes(x = x, y = y, colour = modello), linewidth = 1) +
  scale_colour_manual(values = c(Esponenziale = col_geo[2], Weibull = col_geo[3])) +
  coord_cartesian(ylim = c(0, 1.4 * max(hist(x, breaks = 30, plot = FALSE)$density))) +
  labs(title = "Intervalli fra esplosioni successive", subtitle = paste(length(x), "intervalli; forma della Weibull", round(k, 2)),
       x = "Intervallo fra eventi [minuti]", y = "Densità")
sopr <- data.frame(x = sort(x), y = 1 - (seq_along(x) - 0.5) / length(x))
curve <- rbind(data.frame(x = griglia$x, y = exp(-griglia$x / mean(x)), modello = "Esponenziale"),
               data.frame(x = griglia$x, y = exp(-(griglia$x / s)^k), modello = "Weibull"))
g2 <- ggplot(sopr, aes(x = x, y = y)) +
  geom_point(colour = col_geo[1], size = 1.6, alpha = 0.7) +
  geom_line(data = curve, aes(colour = modello), linewidth = 1) +
  geom_vline(xintercept = c(t0, t0 + w), linetype = 2, colour = "grey45") +
  scale_y_log10() + scale_colour_manual(values = c(Esponenziale = col_geo[2], Weibull = col_geo[3])) +
  labs(title = "Funzione di sopravvivenza degli intervalli", subtitle = "Tratteggi: tempo trascorso e fine della finestra",
       x = "Intervallo [minuti]", y = "Quota di intervalli più lunghi")
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
