# GeoStat Lab · L’età della base di una sequenza di loess di Chronos f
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
  # Modello età-profondità
  modello = "interpolazione",
  # Ancora esclusa, numerata dall’alto (0: nessuna)
  esclusa = 0,
  # Profondità di cui stimare l’età [cm]
  profondita = 1150,
  # Seme riproducibile: Il seme determina le 2000 simulazioni delle età delle ancore.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Sezione: le righe di tipo ancora portano profondità, età e deviazione standard delle datazioni,
# quelle di tipo campione profondità e valore del proxy. L'ancora esclusa è numerata dall'alto.
anc <- observations[observations$tipo == "ancora", ]
cmp <- observations[observations$tipo == "campione", ]
anc <- anc[order(anc$profondita), ]
usate <- if (p$esclusa > 0) anc[-p$esclusa, ] else anc
stopifnot(nrow(usate) >= 3, all(usate$sd_anni > 0), !anyNA(cmp$proxy))

# Modello età-profondità: interpolazione lineare fra le ancore, prolungata oltre le estreme con i segmenti
# terminali, oppure retta dei minimi quadrati pesati con 1/sd². Ogni simulazione estrae le età delle ancore
# dalle loro distribuzioni normali; con l'interpolazione si scartano le simulazioni con età non crescenti.
prolunga <- function(x, y, z) {
  out <- approx(x, y, z)$y
  k <- length(x)
  sopra <- z < x[1]
  sotto <- z > x[k]
  out[sopra] <- y[1] + (z[sopra] - x[1]) * (y[2] - y[1]) / (x[2] - x[1])
  out[sotto] <- y[k] + (z[sotto] - x[k]) * (y[k] - y[k - 1]) / (x[k] - x[k - 1])
  out
}
eta_a <- function(e, z) {
  if (p$modello == "interpolazione") return(prolunga(usate$profondita, e, z))
  b <- lm.wfit(cbind(1, usate$profondita), e, 1 / usate$sd_anni^2)$coefficients
  b[1] + b[2] * z
}
simulazioni <- 2000
k <- nrow(usate)
E <- matrix(rnorm(simulazioni * k, rep(usate$eta_anni, simulazioni), rep(usate$sd_anni, simulazioni)),
            simulazioni, k, byrow = TRUE)
if (p$modello == "interpolazione") E <- E[apply(E, 1, function(e) all(diff(e) > 0)), , drop = FALSE]
stopifnot(nrow(E) >= 50)
z <- c(p$profondita, 720, 880, usate$profondita, cmp$profondita)
A <- t(apply(E, 1, eta_a, z = z))

# Età della profondità scelta; durata dell'intervallo fra 720 e 880 cm calcolata entro ogni
# simulazione oppure con estremi presi da simulazioni diverse; accordo delle ancore con il modello mediano.
q <- function(x) quantile(x, c(0.025, 0.5, 0.975), names = FALSE)
eta_p <- q(A[, 1])
durata <- A[, 3] - A[, 2]
indipendente <- A[, 3] - sample(A[, 2])
mediana <- apply(A, 2, median)
residui <- (mediana[3 + seq_len(k)] - usate$eta_anni) / usate$sd_anni
eta_c <- mediana[-(1:(3 + k))]
fuori <- p$profondita < min(usate$profondita) || p$profondita > max(usate$profondita)
metrics <- metric(
  "Ancore usate" = k,
  "Simulazioni accettate [%]" = f(100 * nrow(E) / simulazioni),
  "Età mediana alla profondità scelta [anni]" = round(eta_p[2]),
  "Limite inferiore al 95% [anni]" = round(eta_p[1]),
  "Limite superiore al 95% [anni]" = round(eta_p[3]),
  "Estrapolazione" = if (fuori) "sì" else "no",
  "Durata dell’intervallo [anni]" = round(median(durata)),
  "Ampiezza al 95% della durata [anni]" = round(diff(q(durata)[c(1, 3)])),
  "Ampiezza al 95% con estremi indipendenti [anni]" = round(diff(q(indipendente)[c(1, 3)])),
  "Tasso di accumulo nell’intervallo [cm per secolo]" = f(100 * (880 - 720) / median(durata)),
  "Scarto normalizzato medio delle ancore" = f(sqrt(mean(residui^2))),
  "Passo temporale massimo fra campioni [anni]" = round(max(diff(eta_c))),
  "Passo temporale minimo fra campioni [anni]" = round(min(diff(eta_c)))
)
data <- data.frame(profondita = cmp$profondita, eta_mediana = round(eta_c), proxy = cmp$proxy)

# Modello età-profondità con la banda al 95% e le ancore; proxy sulla scala del tempo con l'intervallo
# fra 720 e 880 cm; distribuzioni della durata con estremi della stessa simulazione e indipendenti.
fascia <- data.frame(prof = z[-(1:(3 + k))], basso = apply(A[, -(1:(3 + k))], 2, quantile, 0.025),
                     mediana = eta_c, alto = apply(A[, -(1:(3 + k))], 2, quantile, 0.975))
anc$stato <- ifelse(seq_len(nrow(anc)) == p$esclusa, "Esclusa", "Usata")
g1 <- ggplot(fascia, aes(prof)) +
  geom_ribbon(aes(ymin = basso, ymax = alto), fill = col_geo[1], alpha = 0.25) +
  geom_line(aes(y = mediana), colour = col_geo[1], linewidth = 1) +
  geom_pointrange(data = anc, aes(x = profondita, y = eta_anni, ymin = eta_anni - 2 * sd_anni,
                                  ymax = eta_anni + 2 * sd_anni, colour = stato), inherit.aes = FALSE) +
  geom_vline(xintercept = p$profondita, linetype = "dashed", colour = "grey45") +
  scale_colour_manual(values = c("Usata" = "#122D3B", "Esclusa" = col_geo[2]), drop = FALSE) +
  scale_x_reverse() + coord_flip() +
  labs(title = "Modello età-profondità", subtitle = paste("Modello:", p$modello, "· banda al 95% · barre: ±2 sd"),
       x = "Profondità [cm]", y = "Età [anni]")
lim <- median(A[, 2])
lim2 <- median(A[, 3])
g2 <- ggplot(data, aes(eta_mediana, proxy)) +
  annotate("rect", xmin = lim, xmax = lim2, ymin = -Inf, ymax = Inf, fill = col_geo[2], alpha = 0.15) +
  geom_line(colour = "grey60", linewidth = 0.4) + geom_point(colour = col_geo[1], size = 1.2) +
  labs(title = "Proxy sulla scala del tempo",
       subtitle = "Età mediane dei campioni · area: intervallo fra 720 e 880 cm",
       x = "Età [anni]", y = "Suscettività magnetica [10⁻⁸ m³/kg]")
durate <- data.frame(d = c(durata, indipendente),
                     modo = rep(c("Estremi della stessa simulazione", "Estremi indipendenti"),
                                each = length(durata)))
g3 <- ggplot(durate, aes(d, fill = modo)) + geom_density(alpha = 0.45, colour = NA) +
  scale_fill_manual(values = col_geo[1:2]) +
  labs(title = "Durata dell’intervallo", subtitle = "Fra 720 e 880 cm", x = "Durata [anni]",
       y = "Densità")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
