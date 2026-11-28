# GeoStat Lab · L’abbassamento della falda nelle oasi di Nivalis b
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
  # Stagione nella scomposizione STL
  stagione = "periodica",
  # Evento documentato
  evento = "escluso",
  # Errore standard della pendenza
  correzione = "nessuna",
  # Primo anno analizzato
  anno_iniziale = 2000,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Profondità della falda nel pozzo di osservazione: 12 valori per anno a intervalli regolari, con il tempo in anni decimali.
# L'analisi inizia dall'anno scelto e prosegue fino all'ultima osservazione.
d <- data.frame(data = observations$data, t = observations$anno_decimale, y = observations$valore)
stopifnot(!anyNA(d$y), all(diff(d$t) > 0))
d <- d[d$t >= p$anno_iniziale - 1e-6, ]
serie <- ts(d$y, start = c(floor(d$t[1]), round((d$t[1] %% 1) * 12) + 1), frequency = 12)

# Scomposizione STL: la stagione periodica ripete lo stesso ciclo in ogni anno, quella variabile
# (finestra di 7 anni) può cambiare forma e ampiezza da un anno all'altro.
scomp <- stl(serie, s.window = if (p$stagione == "periodica") "periodic" else 7)
comp <- as.data.frame(scomp$time.series)
d$destag <- d$y - comp$seasonal

# Retta della serie destagionalizzata; con il controllo attivo si aggiunge il termine dell'evento
# documentato, una variazione di pendenza dall’apertura del nuovo campo pozzi, nel gennaio 2012, purché l'evento cada almeno un anno dentro il periodo analizzato.
d$evento <- pmax(d$t - 2012, 0)
stima_evento <- p$evento == "incluso" && 2012 > min(d$t) + 1 && 2012 < max(d$t) - 1
modello <- if (stima_evento) lm(destag ~ t + evento, data = d) else lm(destag ~ t, data = d)
s <- summary(modello)$coefficients
d$stima <- fitted(modello)
res <- residuals(modello)

# Autocorrelazione dei residui al ritardo 1 e numerosità efficace n (1 - r1) / (1 + r1): con residui
# dipendenti l'errore standard della pendenza cresce e i gradi di libertà diminuiscono. Il minimo k + 2
# lascia almeno due gradi di libertà al quantile di Student.
r1 <- acf(res, lag.max = 1, plot = FALSE)$acf[2]
n <- nrow(d)
k <- length(coef(modello))
n_eff <- if (p$correzione == "ar1") max(n * (1 - max(r1, 0)) / (1 + max(r1, 0)), k + 2) else n
se <- s["t", 2] * sqrt((n - k) / (n_eff - k))
q <- qt(0.975, n_eff - k)
ampiezza <- function(x) diff(range(x)) / 2
metrics <- metric(
  "Osservazioni" = n,
  "Pendenza [m/anno]" = f(s["t", 1]),
  "Errore standard della pendenza" = f(se, 2),
  "Limite inferiore al 95%" = f(s["t", 1] - q * se),
  "Limite superiore al 95%" = f(s["t", 1] + q * se),
  "Variazione della pendenza dal 2012 [m/anno]" = if (stima_evento) f(s["evento", 1]) else "non stimato",
  "Autocorrelazione dei residui al ritardo 1" = f(r1, 2),
  "Numerosità efficace" = round(n_eff),
  "Ampiezza stagionale del primo anno [m]" = f(ampiezza(comp$seasonal[1:12])),
  "Ampiezza stagionale dell’ultimo anno [m]" = f(ampiezza(tail(comp$seasonal, 12)))
)
data <- data.frame(data = d$data, t = d$t, valore = d$y, trend = round(comp$trend, 3),
                   stagione = round(comp$seasonal, 3), destagionalizzata = round(d$destag, 3),
                   residuo = round(res, 3))

# Serie con il trend STL e la retta stimata; componenti della scomposizione; autocorrelazione dei
# residui della retta fino a due anni di ritardo.
g1 <- ggplot(d, aes(t)) +
  geom_line(aes(y = y, colour = "Osservazioni"), linewidth = 0.4, alpha = 0.7) +
  geom_line(aes(y = comp$trend, colour = "Trend STL"), linewidth = 1) +
  geom_line(aes(y = stima, colour = "Retta stimata"), linewidth = 1, linetype = "22") +
  geom_vline(xintercept = 2012, colour = "grey40", linetype = "dotted") +
  annotate("label", x = 2012, y = max(d$y), label = "Nuovo campo pozzi", size = 3.8,
           label.size = 0, fill = "#F5F6F3", hjust = 0.5, vjust = 1) +
  coord_cartesian(xlim = range(d$t)) +
  scale_colour_manual(values = c("Osservazioni" = "grey55", "Trend STL" = col_geo[1],
                                 "Retta stimata" = col_geo[2])) +
  labs(title = "Profondità della falda",
       subtitle = paste("Dal", p$anno_iniziale, "· stagione", p$stagione, "· evento",
                        if (stima_evento) "stimato" else "non stimato"),
       x = "Anno", y = "Profondità dal piano campagna [m]")
lunga <- data.frame(t = rep(d$t, 3), valore = c(comp$trend, comp$seasonal, comp$remainder),
                    componente = factor(rep(c("Trend", "Stagione", "Resto"), each = n),
                                        levels = c("Trend", "Stagione", "Resto")))
g2 <- ggplot(lunga, aes(t, valore)) + geom_line(colour = col_geo[1], linewidth = 0.5) +
  facet_wrap(~componente, ncol = 1, scales = "free_y") +
  labs(title = "Componenti della scomposizione STL", subtitle = paste("Stagione", p$stagione),
       x = "Anno", y = "m")
a <- acf(res, lag.max = 2 * 12, plot = FALSE)
ac <- data.frame(lag = as.vector(a$lag)[-1], r = as.vector(a$acf)[-1])
g3 <- ggplot(ac, aes(lag, r)) + geom_hline(yintercept = 0, colour = "grey50") +
  geom_hline(yintercept = c(-1, 1) * 1.96 / sqrt(n), colour = col_geo[2], linetype = "dashed") +
  geom_segment(aes(xend = lag, yend = 0), colour = col_geo[1], linewidth = 0.8) +
  labs(title = "Autocorrelazione dei residui della retta", subtitle = "Linee tratteggiate: ±1,96/√n",
       x = "Ritardo [mesi]", y = "Autocorrelazione")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
