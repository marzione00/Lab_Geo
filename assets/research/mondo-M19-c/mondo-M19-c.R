# GeoStat Lab · Otto datazioni al radiocarbonio di un livello di torba di Eone c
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
  # Analisi anomale
  esclusione = "nessuna",
  # Soglia dello scarto normalizzato
  soglia = 2.5,
  # Incertezza della media
  incertezza = "interna",
  # Incertezza sistematica a 1σ [%]
  sistematica = 0,
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Datazioni al radiocarbonio dello stesso livello di torba: ogni riga è un'analisi con età ed errore standard analitico (1σ) in anni BP.
d <- observations
stopifnot(all(c("analisi", "eta", "sigma") %in% names(d)), !anyNA(d$eta), all(d$sigma > 0), nrow(d) >= 4)

# Media pesata con pesi 1/σ², errore standard interno e MSWD; esclusione iterativa facoltativa
# dell'analisi con lo scarto normalizzato più grande finché tutti gli scarti restano sotto la soglia.
pesata <- function(x, s) {
  w <- 1 / s^2
  m <- sum(w * x) / sum(w)
  list(m = m, se = sqrt(1 / sum(w)), mswd = sum(w * (x - m)^2) / (length(x) - 1))
}
usa <- rep(TRUE, nrow(d))
if (p$esclusione == "iterativa") repeat {
  r <- pesata(d$eta[usa], d$sigma[usa])
  z <- abs(d$eta - r$m) / d$sigma
  z[!usa] <- 0
  if (max(z) <= p$soglia || sum(usa) <= 4) break
  usa[which.max(z)] <- FALSE
}
r <- pesata(d$eta[usa], d$sigma[usa])
gl <- sum(usa) - 1

# Incertezza al 95%: interna con il quantile normale, oppure esterna, moltiplicata per la radice dell'MSWD
# quando supera 1 e con il quantile di Student; la parte sistematica si somma in quadratura.
esterna <- p$incertezza == "esterna" && r$mswd > 1
semi_analitica <- if (esterna) qt(0.975, gl) * r$se * sqrt(r$mswd) else qnorm(0.975) * r$se
semi <- sqrt(semi_analitica^2 + (qnorm(0.975) * p$sistematica / 100 * r$m)^2)
eccesso <- if (r$mswd <= 1) 0 else uniroot(function(t) pesata(d$eta[usa], sqrt(d$sigma[usa]^2 + t^2))$mswd - 1,
                                         c(0, 10 * sd(d$eta[usa]) + max(d$sigma)))$root
metrics <- metric(
  "Analisi" = nrow(d),
  "Analisi usate" = sum(usa),
  "Analisi escluse" = sum(!usa),
  "Media pesata [anni BP]" = f(r$m, 5),
  "Errore standard interno [anni BP]" = f(r$se, 3),
  "Semiampiezza al 95% [anni BP]" = f(semi, 3),
  "MSWD" = f(r$mswd),
  "Limite superiore accettabile dell’MSWD" = f(1 + 2 * sqrt(2 / gl)),
  "p del test chi quadrato" = if (pchisq(r$mswd * gl, gl, lower.tail = FALSE) < 0.001) "< 0.001" else
    f(pchisq(r$mswd * gl, gl, lower.tail = FALSE), 2),
  "Dispersione in eccesso [anni BP]" = f(eccesso, 3),
  "Media aritmetica [anni BP]" = f(mean(d$eta[usa]), 5),
  "Mediana [anni BP]" = f(median(d$eta[usa]), 5)
)
data <- data.frame(d, usata = usa, scarto_normalizzato = round((d$eta - r$m) / d$sigma, 3))

# Età ordinate con barre a 2σ e fascia della media; densità come somma di curve normali; grafico radiale
# semplificato, con lo scarto normalizzato in funzione della precisione 1/σ.
o <- order(d$eta)
pt <- data.frame(rango = seq_along(o), eta = d$eta[o], sigma = d$sigma[o],
                 stato = ifelse(usa[o], "Usata", "Esclusa"))
g1 <- ggplot(pt, aes(rango, eta, colour = stato)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = r$m - semi, ymax = r$m + semi, fill = col_geo[1],
           alpha = 0.15) +
  geom_hline(yintercept = r$m, colour = col_geo[1]) +
  geom_errorbar(aes(ymin = eta - 2 * sigma, ymax = eta + 2 * sigma), width = 0) + geom_point(size = 2) +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2])) +
  labs(title = "Età ordinate", subtitle = "Barre: ±2σ · fascia: media pesata con semiampiezza al 95%",
       x = "Rango", y = "Età [anni BP]")
griglia <- seq(min(d$eta - 3 * d$sigma), max(d$eta + 3 * d$sigma), length.out = 400)
dens <- function(sel) sapply(griglia, function(t) mean(dnorm(t, d$eta[sel], d$sigma[sel])))
dd <- data.frame(eta = rep(griglia, 2), densita = c(dens(rep(TRUE, nrow(d))), dens(usa)),
                 insieme = rep(c("Tutte le analisi", "Analisi usate"), each = length(griglia)))
g2 <- ggplot(dd, aes(eta, densita, colour = insieme)) + geom_line(linewidth = 1) +
  geom_vline(xintercept = r$m, linetype = "dashed", colour = "grey40") +
  scale_colour_manual(values = c("Tutte le analisi" = col_geo[2], "Analisi usate" = "#122D3B")) +
  labs(title = "Densità delle età", subtitle = "Somma di curve normali · tratteggio: media pesata",
       x = "Età [anni BP]", y = "Densità")
radiale <- data.frame(prec = 1 / d$sigma, z = (d$eta - r$m) / d$sigma, stato = ifelse(usa, "Usata", "Esclusa"))
g3 <- ggplot(radiale, aes(prec, z, colour = stato)) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = -2, ymax = 2, fill = "grey80", alpha = 0.3) +
  geom_hline(yintercept = 0, colour = "grey50") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2])) +
  labs(title = "Scarti normalizzati", subtitle = "Fascia: ±2 · ascissa: precisione dell’analisi",
       x = "Precisione 1/σ [1/anni BP]", y = "(età − media pesata) / σ")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
