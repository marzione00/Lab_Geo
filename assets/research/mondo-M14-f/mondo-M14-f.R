# GeoStat Lab · La dose di un evento di particelle eccezionale sulla superficie di Pyra f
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
  # Modello dei massimi annuali
  modello = "gumbel",
  # Tempo di ritorno [anni]
  tempo = 100,
  # Anni analizzati, a partire dal più recente
  anni = 40,
  # Seme riproducibile: Il seme determina le 300 serie simulate del bootstrap parametrico.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Dose massima annuale da eventi di particelle: un massimo per anno. L'analisi usa gli ultimi p$anni anni disponibili.
d <- observations[order(observations$anno), ]
d <- tail(d, p$anni)
x <- d$massimo
n <- length(x)
stopifnot(n >= 10, !anyNA(x))

# Log-verosimiglianza negativa della GEV, con forma xi; per xi = 0 coincide con quella della Gumbel.
# La stima parte dai momenti della Gumbel e cerca il minimo con optim.
nll <- function(q, x) {
  mu <- q[1]; s <- exp(q[2]); xi <- q[3]; z <- (x - mu) / s
  if (abs(xi) > 1) return(1e10)
  if (abs(xi) < 1e-8) return(length(x) * log(s) + sum(z) + sum(exp(-z)))
  t <- 1 + xi * z
  if (any(t <= 0)) return(1e10)
  length(x) * log(s) + (1 + 1 / xi) * sum(log(t)) + sum(t^(-1 / xi))
}
stima <- function(x, modello) {
  s0 <- sqrt(6) * sd(x) / pi
  m0 <- mean(x) - 0.5772 * s0
  if (modello == "gumbel") {
    o <- optim(c(m0, log(s0)), function(q) nll(c(q, 0), x))
    return(c(o$par[1], exp(o$par[2]), 0, o$value))
  }
  o <- optim(c(m0, log(s0), 0.05), nll, x = x, control = list(maxit = 2000))
  c(o$par[1], exp(o$par[2]), o$par[3], o$value)
}
livello <- function(q, T) {
  y <- -log(1 - 1 / T)
  if (abs(q[3]) < 1e-8) q[1] - q[2] * log(y) else q[1] - q[2] / q[3] * (1 - y^(-q[3]))
}
simula <- function(q, n) {
  y <- -log(runif(n))
  if (abs(q[3]) < 1e-8) q[1] - q[2] * log(y) else q[1] + q[2] / q[3] * (y^(-q[3]) - 1)
}

# Stima del modello scelto e confronto delle due stime con l'AIC; bootstrap parametrico: 300 serie della
# stessa lunghezza simulate dal modello stimato, ristimate, danno l'intervallo dei livelli di ritorno.
q <- stima(x, p$modello)
gum <- stima(x, "gumbel")
gev <- stima(x, "gev")
periodi <- exp(seq(log(1.1), log(max(1000, p$tempo)), length.out = 40))
boot <- t(replicate(300, {
  qb <- stima(simula(q, n), p$modello)
  sapply(c(p$tempo, periodi), livello, q = qb)
}))
ci <- quantile(boot[, 1], c(0.025, 0.975), names = FALSE)
ripartizione <- function(v) {
  z <- (v - q[1]) / q[2]
  if (abs(q[3]) < 1e-8) return(exp(-exp(-z)))
  t <- 1 + q[3] * z
  if (t <= 0) return(if (q[3] < 0) 1 else 0)
  exp(-t^(-1 / q[3]))
}
Fmax <- ripartizione(max(x))
metrics <- metric(
  "Anni analizzati" = n,
  "Posizione [mGy]" = f(q[1]),
  "Scala [mGy]" = f(q[2]),
  "Forma" = f(q[3], 2),
  "AIC del GEV meno AIC della Gumbel" = f(2 * (gev[4] + 3) - 2 * (gum[4] + 2), 2),
  "Livello di ritorno [mGy]" = f(livello(q, p$tempo)),
  "Limite inferiore al 95% [mGy]" = f(ci[1]),
  "Limite superiore al 95% [mGy]" = f(ci[2]),
  "Massimo osservato [mGy]" = f(max(x)),
  "Tempo di ritorno del massimo osservato [anni]" =
    if (Fmax < 1) f(1 / (1 - Fmax)) else "oltre il limite superiore",
  "Limite superiore della distribuzione [mGy]" = if (q[3] < 0) f(q[1] - q[2] / q[3]) else "assente",
  "Probabilità di almeno un superamento in 10 anni [%]" =
    f(100 * (1 - (1 - 1 / p$tempo)^10))
)
data <- data.frame(anno = d$anno, massimo = x, rango = rank(-x, ties.method = "first"),
                   periodo_empirico = round((n + 1) / rank(-x, ties.method = "first"), 2))

# Livelli di ritorno stimati con la banda bootstrap e i massimi osservati in posizione di Weibull;
# serie dei massimi annuali; quantili del modello contro valori osservati.
curva <- data.frame(T = periodi, z = sapply(periodi, livello, q = q),
                    basso = apply(boot[, -1], 2, quantile, 0.025),
                    alto = apply(boot[, -1], 2, quantile, 0.975))
g1 <- ggplot(curva, aes(T)) +
  geom_ribbon(aes(ymin = basso, ymax = alto), fill = col_geo[1], alpha = 0.2) +
  geom_line(aes(y = z), colour = col_geo[1], linewidth = 1) +
  geom_point(data = data, aes(periodo_empirico, massimo), colour = col_geo[2], size = 1.8) +
  geom_vline(xintercept = p$tempo, linetype = "dashed", colour = "grey45") +
  scale_x_log10() +
  labs(title = "Livelli di ritorno della dose",
       subtitle = paste("Modello", p$modello, "· banda bootstrap al 95% · punti: massimi osservati"),
       x = "Tempo di ritorno [anni]", y = "Dose [mGy]")
g2 <- ggplot(d, aes(anno, massimo)) +
  geom_segment(aes(xend = anno, yend = min(massimo)), colour = "grey70") +
  geom_point(colour = col_geo[1], size = 1.8) +
  geom_hline(yintercept = livello(q, p$tempo), colour = col_geo[2], linetype = "dashed") +
  labs(title = "Massimi annuali", subtitle = paste("Tratteggio: livello di ritorno a", p$tempo, "anni"),
       x = "Anno", y = "Dose [mGy]")
qq <- data.frame(teorico = sapply(seq_len(n) / (n + 1), function(pr) livello(q, 1 / (1 - pr))),
                 osservato = sort(x))
g3 <- ggplot(qq, aes(teorico, osservato)) + geom_abline(slope = 1, intercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2) +
  labs(title = "Quantili del modello e osservati", subtitle = paste("Modello", p$modello),
       x = "Quantile del modello", y = "Valore osservato")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
