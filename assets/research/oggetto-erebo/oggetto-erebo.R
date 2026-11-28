# GeoStat Lab · La massa di Erebo da un’orbita stellare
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
  # Distanza di Erebo [kpc]
  distanza = 8.2,
  # Ultimo anno di osservazione
  fine = 2026,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Epoche fino all’anno scelto; posizioni in millisecondi d’arco rispetto a Erebo.
sel <- observations[observations$anno <= p$fine, ]
stopifnot(nrow(sel) >= 8)

# Posizione sul cielo per i sette elementi orbitali (periodo, eccentricità, semiasse,
# inclinazione, nodo, argomento del pericentro, epoca del pericentro):
# equazione di Keplero con il metodo di Newton e costanti di Thiele-Innes.
posizione <- function(el, t) {
  P <- el[1]; e <- el[2]; a <- el[3]; rad <- el[4:6] * pi / 180
  M <- 2 * pi * (t - el[7]) / P
  E <- M
  for (k in 1:40) E <- E - (E - e * sin(E) - M) / (1 - e * cos(E))
  X <- cos(E) - e; Y <- sqrt(1 - e^2) * sin(E)
  ci <- cos(rad[1]); cn <- cos(rad[2]); sn <- sin(rad[2]); cw <- cos(rad[3]); sw <- sin(rad[3])
  cbind(est = a * ((cw * sn + sw * cn * ci) * X + (-sw * sn + cw * cn * ci) * Y),
        nord = a * ((cw * cn - sw * sn * ci) * X + (-sw * cn - cw * sn * ci) * Y))
}
chi2 <- function(el) {
  q <- posizione(el, sel$anno)
  sum(((q[, 1] - sel$est_mas)^2 + (q[, 2] - sel$nord_mas)^2) / sel$errore_mas^2)
}

# Minimi quadrati pesati con vincoli sui parametri, da valori iniziali approssimati;
# la covarianza dei parametri viene dall’inversa della curvatura nel minimo.
# parscale indica la scala di variazione di ciascun parametro: con elementi che si
# determinano a precisioni diverse di cento volte, l’ottimizzatore ne ha bisogno per arrivare al minimo.
inizio <- c(15, 0.8, 110, 130, 220, 60, 2002.5)
basso <- c(10, 0.5, 50, 90, 150, 0, 2000)
alto <- c(25, 0.98, 200, 180, 300, 180, 2006)
scala <- c(0.01, 0.001, 0.1, 0.1, 0.1, 0.1, 0.01)
fit <- optim(inizio, chi2, method = "L-BFGS-B", lower = basso, upper = alto,
             control = list(maxit = 2000, parscale = scala))
cov <- solve(optimHess(fit$par, chi2) / 2)
se <- sqrt(diag(cov))

# Massa dalla terza legge di Keplero: a in UA = a in secondi d’arco per la distanza in parsec.
D <- p$distanza * 1000
aAU <- fit$par[3] / 1000 * D
massa <- aAU^3 / fit$par[1]^2
rel_orbita <- sqrt(9 * (se[3] / fit$par[3])^2 + 4 * (se[1] / fit$par[1])^2 -
                     12 * cov[1, 3] / (fit$par[1] * fit$par[3]))
rel_distanza <- 3 * 0.1 / p$distanza
elementi <- c("periodo_anni", "eccentricita", "semiasse_mas", "inclinazione_gradi",
              "nodo_gradi", "pericentro_gradi", "anno_pericentro")
data <- data.frame(elemento = elementi, stima = fit$par, errore = se)
metrics <- metric(
  "Epoche usate" = nrow(sel),
  "Periodo [anni]" = paste(f(fit$par[1], 5), "±", f(se[1], 2)),
  "Eccentricità" = paste(f(fit$par[2], 4), "±", f(se[2], 2)),
  "Semiasse [mas]" = paste(f(fit$par[3], 5), "±", f(se[3], 2)),
  "Massa [milioni di masse solari]" = f(massa / 1e6, 4),
  "Errore relativo dall’orbita" = f(rel_orbita, 2),
  "Errore relativo da 0,1 kpc di distanza" = f(rel_distanza, 2),
  "Chi quadrato ridotto" = f(fit$value / (2 * nrow(sel) - 7))
)

# Orbita stimata sul cielo (est verso sinistra, come nelle carte celesti) e residui per epoca.
curva <- as.data.frame(posizione(fit$par, seq(fit$par[7], fit$par[7] + fit$par[1], length.out = 400)))
g1 <- ggplot(sel, aes(x = est_mas, y = nord_mas)) +
  geom_path(data = curva, aes(x = est, y = nord), colour = col_geo[2]) +
  geom_point(colour = col_geo[1], size = 2, alpha = 0.75) +
  annotate("point", x = 0, y = 0, shape = 3, size = 4) +
  scale_x_reverse(breaks = seq(-100, 100, 50)) + coord_equal() +
  labs(title = "Orbita della stella attorno a Erebo", subtitle = paste("Epoche fino al", p$fine),
       x = "Est [mas]", y = "Nord [mas]")
pos <- posizione(fit$par, sel$anno)
residui <- data.frame(anno = rep(sel$anno, 2),
                      residuo = c(sel$est_mas - pos[, 1], sel$nord_mas - pos[, 2]) / rep(sel$errore_mas, 2),
                      coordinata = rep(c("Est", "Nord"), each = nrow(sel)))
g2 <- ggplot(residui, aes(x = anno, y = residuo, colour = coordinata)) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_point(size = 1.8) +
  scale_colour_manual(values = col_geo[c(1, 3)]) +
  labs(title = "Residui normalizzati", subtitle = "Residuo diviso per l’errore di ciascuna coordinata",
       x = "Anno", y = "Residuo / errore", colour = NULL)
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
