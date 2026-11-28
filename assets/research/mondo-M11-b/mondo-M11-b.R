# GeoStat Lab · Biomassa delle foreste di Siro b e validazione spaziale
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
  # Vicini per l’indice di Moran
  k = 6,
  # Tendenza lineare nelle coordinate
  tendenza = "conservata",
  # Validazione
  validazione = "singola",
  # Esponente di IDW
  potenza = 2,
  # Seme riproducibile: Il seme determina le 499 permutazioni del test di Moran; gli altri risultati non dipendono dal seme.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Parcelle di inventario forestale: coordinate est_km e nord_km in km e valore biomassa_Mgha. Con la tendenza rimossa l'analisi usa i
# residui di una regressione lineare sulle coordinate; nelle previsioni la tendenza viene aggiunta di nuovo.
d <- data.frame(x = observations$est_km, y = observations$nord_km, z = observations$biomassa_Mgha)
stopifnot(!anyNA(d), !any(duplicated(d[, c("x", "y")])))
n <- nrow(d)
piano <- lm(z ~ x + y, data = d)
d$r <- if (p$tendenza == "rimossa") residuals(piano) else d$z - mean(d$z)
D <- as.matrix(dist(d[, c("x", "y")]))

# Indice di Moran con pesi binari verso i k siti più vicini, resi simmetrici. Il test di permutazione
# rimescola i valori sui siti con la geometria fissa: 499 permutazioni danno la distribuzione di riferimento.
W <- t(apply(D, 1, function(riga) replace(numeric(n), order(riga)[2:(p$k + 1)], 1)))
W <- pmax(W, t(W))
moran <- function(v) { v <- v - mean(v); n / sum(W) * sum(W * outer(v, v)) / sum(v^2) }
I <- moran(d$r)
permutati <- replicate(499, moran(sample(d$r)))
p_moran <- (1 + sum(permutati >= I)) / 500

# Semivariogramma empirico: semidifferenze quadratiche delle coppie raggruppate in 12 classi di distanza fino
# a metà della distanza massima. Modello esponenziale con pepita, contributo e range pratico, stimato ai minimi
# quadrati pesati per il numero di coppie di ogni classe; parscale porta i tre parametri su scale confrontabili.
coppie <- which(upper.tri(D), arr.ind = TRUE)
h <- D[coppie]
g <- 0.5 * (d$r[coppie[, 1]] - d$r[coppie[, 2]])^2
limite <- max(h) / 2
classe <- cut(h, seq(0, limite, length.out = 13))
vario <- data.frame(h = tapply(h, classe, mean), gamma = tapply(g, classe, mean),
                    coppie = as.vector(table(classe)))
vario <- vario[vario$coppie > 0, ]
esponenziale <- function(q, h) q[1] + q[2] * (1 - exp(-3 * h / q[3]))
scarto <- function(q) sum(vario$coppie * (vario$gamma - esponenziale(q, vario$h))^2)
alto <- max(vario$gamma)
fit <- optim(c(min(vario$gamma) / 2, alto / 2, limite / 2), scarto, method = "L-BFGS-B",
             lower = c(0, alto * 1e-6, limite / 50), upper = c(alto, 3 * alto, 3 * limite),
             control = list(parscale = c(alto, alto, limite)))
pepita <- fit$par[1]
soglia <- fit$par[1] + fit$par[2]

# Validazione: si escludono a turno un sito oppure un blocco di una griglia 4 x 4, si prevedono i siti
# esclusi con IDW di esponente p dai siti rimasti e si confronta l'errore con quello della loro media.
gruppo <- if (p$validazione == "singola") seq_len(n) else
  interaction(cut(d$x, 4), cut(d$y, 4), drop = TRUE)
prevedi <- function(dentro, nuovi) {
  base <- if (p$tendenza == "rimossa") lm(z ~ x + y, data = dentro) else NULL
  res <- if (is.null(base)) dentro$z else residuals(base)
  tend <- if (is.null(base)) 0 else predict(base, nuovi)
  tend + idw(as.matrix(dentro[, c("x", "y")]), res, as.matrix(nuovi[, c("x", "y")]), p$potenza)
}
prev <- media <- numeric(n)
for (b in unique(gruppo)) {
  fuori <- gruppo == b
  prev[fuori] <- prevedi(d[!fuori, ], d[fuori, ])
  media[fuori] <- mean(d$z[!fuori])
}
rmse <- function(e) sqrt(mean(e^2))
metrics <- metric(
  "Siti" = n,
  "Indice di Moran" = f(I),
  "p del test di permutazione" = f(p_moran, 2),
  "Pepita [(Mg/ha)²]" = f(pepita),
  "Soglia [(Mg/ha)²]" = f(soglia),
  "Quota della pepita [%]" = f(100 * pepita / soglia),
  "Range pratico [km]" = f(fit$par[3]),
  "Gruppi di validazione" = length(unique(gruppo)),
  "RMSE di IDW [Mg/ha]" = f(rmse(prev - d$z)),
  "RMSE della media [Mg/ha]" = f(rmse(media - d$z)),
  "Rapporto fra i due RMSE" = f(rmse(prev - d$z) / rmse(media - d$z))
)
data <- data.frame(sito = observations$sito, x = d$x, y = d$y, valore = d$z, previsione = signif(prev, 4),
                   media = signif(media, 4), gruppo = as.integer(factor(gruppo)))

# Carta della previsione IDW con tutti i siti; semivariogramma con il modello; valori osservati contro
# previsioni della validazione.
griglia <- expand.grid(x = seq(min(d$x), max(d$x), length.out = 60),
                       y = seq(min(d$y), max(d$y), length.out = 60))
griglia$z <- prevedi(d, griglia)
g1 <- ggplot(griglia, aes(x, y, fill = z)) + geom_raster() + coord_equal() +
  geom_point(data = d, aes(x, y), inherit.aes = FALSE, shape = 21, fill = NA, colour = "#122D3B", size = 1.6) +
  scale_fill_gradientn(colours = c("#153F56", "#298C9C", "#B8CDB2", "#F1D889", "#AD542F"), name = NULL) +
  labs(title = "Biomassa epigea prevista con IDW", subtitle = paste("IDW con esponente", p$potenza, "· tendenza", p$tendenza),
       x = "Est [km]", y = "Nord [km]") +
  theme(legend.position = "right", legend.key.height = unit(1.4, "cm"))
curva <- data.frame(h = seq(0, limite, length.out = 200))
curva$gamma <- esponenziale(fit$par, curva$h)
g2 <- ggplot(vario, aes(h, gamma)) +
  geom_hline(yintercept = c(pepita, soglia), linetype = "dashed", colour = "grey55") +
  geom_line(data = curva, colour = col_geo[2], linewidth = 1) +
  geom_point(aes(size = coppie), colour = col_geo[1], alpha = 0.85) +
  scale_size_area(max_size = 5, guide = "none") +
  labs(title = "Semivariogramma empirico e modello",
       subtitle = "Tratteggio: pepita e soglia; punti proporzionali alle coppie",
       x = "Distanza [km]", y = "Semivarianza [(Mg/ha)²]")
g3 <- ggplot(data.frame(osservato = d$z, previsto = prev), aes(previsto, osservato)) +
  geom_abline(slope = 1, intercept = 0, colour = "grey50") +
  geom_point(colour = col_geo[1], size = 2, alpha = 0.8) +
  labs(title = "Validazione di IDW",
       subtitle = if (p$validazione == "singola") "Esclusione di un sito alla volta" else "Esclusione di un blocco alla volta",
       x = "Previsto [Mg/ha]", y = "Osservato [Mg/ha]")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
