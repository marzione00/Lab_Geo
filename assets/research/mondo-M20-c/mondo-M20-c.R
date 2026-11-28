# GeoStat Lab · Terremoti e sollevamento del suolo nella caldera di Tiche c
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
  # Modello
  famiglia = "poisson",
  # Esposizione
  esposizione = "considerata",
  # Predittori
  modello = "completo",
  # Seme riproducibile: Il seme interviene soltanto nelle operazioni di campionamento; con questi dati i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Terremoti vulcano-tettonici registrati ogni giorno nei due settori della caldera: per ogni unità il conteggio, l'esposizione in ore, la velocità di sollevamento del suolo e il settore.
d <- observations
stopifnot(all(c("terremoti", "ore_rete", "sollevamento_mm_giorno", "settore") %in% names(d)), all(d$terremoti >= 0), all(d$ore_rete > 0),
          all(d$settore %in% c("centrale", "periferico")))
dd <- data.frame(y = d$terremoti, e = d$ore_rete, x = d$sollevamento_mm_giorno, g = factor(d$settore, c("centrale", "periferico")))

# Modello lineare sui conteggi o sui tassi, oppure modello con legame logaritmico e varianza di Poisson,
# con dispersione fissata a 1 o stimata; l'esposizione entra come offset log(e) oppure viene ignorata.
rhs <- if (p$modello == "completo") "x + g" else "g"
off <- p$esposizione == "considerata"
lineare <- p$famiglia == "lineare"
fit <- if (lineare) lm(as.formula(paste(if (off) "I(y / e)" else "y", "~", rhs)), data = dd) else
  glm(as.formula(paste("y ~", rhs, if (off) "+ offset(log(e))" else "")),
      family = if (p$famiglia == "poisson") poisson() else quasipoisson(), data = dd)

# Rapporto fra i tassi dei due gruppi e variazione percentuale per 1 mm/giorno, con intervalli di Wald al
# 95%; parametro di dispersione di Pearson; conteggio previsto per un giorno di 24 ore nel settore centrale con sollevamento di 2 mm/giorno.
z <- qnorm(0.975)
bg <- paste0("g", levels(dd$g)[2])
nuovo <- data.frame(x = 2, g = factor("centrale", levels(dd$g)), e = 24)
if (lineare) {
  mu <- fitted(fit) * if (off) dd$e else 1
  medio <- data.frame(x = mean(dd$x), g = factor(levels(dd$g), levels(dd$g)), e = mean(dd$e))
  m2 <- predict(fit, medio)
  rr <- c(m2[[2]] / m2[[1]], NA_real_, NA_real_)
  dx <- NA_real_
  disp <- NA_real_
  prev <- as.numeric(predict(fit, nuovo, interval = "confidence")) * if (off) nuovo$e else 1
} else {
  mu <- fitted(fit)
  rr <- exp(coef(fit)[[bg]] + c(0, -1, 1) * z * sqrt(vcov(fit)[bg, bg]))
  dx <- if (p$modello == "completo") 100 * (exp(coef(fit)[["x"]] * 1) - 1) else NA_real_
  disp <- sum(residuals(fit, type = "pearson")^2) / df.residual(fit)
  pr <- predict(fit, nuovo, se.fit = TRUE)
  prev <- exp(pr$fit + c(0, -1, 1) * z * pr$se.fit)
}
metrics <- metric(
  "Unità" = nrow(dd),
  "Conteggio totale" = sum(dd$y),
  "Media dei conteggi" = f(mean(dd$y)),
  "Varianza dei conteggi" = f(var(dd$y)),
  "Rapporto fra i tassi periferico/centrale" = f(rr[1]),
  "Limite inferiore al 95%" = f(rr[2]),
  "Limite superiore al 95%" = f(rr[3]),
  "Variazione per 1 mm/giorno di sollevamento [%]" = f(dx),
  "Parametro di dispersione" = f(disp),
  "Unità con previsione negativa" = sum(mu < 0),
  "Conteggio previsto per un giorno di 24 ore nel settore centrale con sollevamento di 2 mm/giorno" = f(prev[1]),
  "Limite inferiore della previsione" = f(prev[2]),
  "Limite superiore della previsione" = f(prev[3])
)
mu <- pmax(mu, 0.05)
data <- data.frame(d, previsto = round(mu, 3), residuo_pearson = round((dd$y - mu) / sqrt(mu), 3))

# Tassi osservati e curve stimate per gruppo; residui di Pearson contro i valori attesi; frequenze osservate
# dei conteggi confrontate con quelle attese sommando le probabilità di Poisson delle singole unità.
nome <- c(lineare = "lineare", poisson = "di Poisson", quasipoisson = "di quasi-Poisson")[[p$famiglia]]
griglia <- expand.grid(x = seq(min(dd$x), max(dd$x), length.out = 60), g = levels(dd$g))
griglia$g <- factor(griglia$g, levels(dd$g))
griglia$e <- mean(dd$e)
curva <- predict(fit, griglia, type = "response")
griglia$tasso <- if (lineare && off) curva else curva / griglia$e
colori <- setNames(col_geo[1:2], levels(dd$g))
g1 <- ggplot(dd, aes(x, y / e, colour = g)) + geom_point(alpha = 0.7, size = 2) +
  geom_line(data = griglia, aes(x, tasso, colour = g), linewidth = 1.1) +
  geom_hline(yintercept = 0, colour = "grey60") + scale_colour_manual(values = colori) +
  labs(title = "Tassi osservati e stimati", subtitle = paste("Modello", nome, "· esposizione", p$esposizione),
       x = "Velocità di sollevamento [mm/giorno]", y = "Terremoti per ora", colour = NULL)
res <- data.frame(mu = mu, r = (dd$y - mu) / sqrt(mu), g = dd$g)
g2 <- ggplot(res, aes(mu, r, colour = g)) +
  geom_hline(yintercept = c(-2, 0, 2), colour = c("grey70", "grey50", "grey70")) +
  geom_point(alpha = 0.7, size = 2) + scale_x_log10() + scale_colour_manual(values = colori) +
  labs(title = "Residui di Pearson", subtitle = "Scarto diviso per la radice del conteggio atteso",
       x = "Conteggio atteso (scala logaritmica)", y = "Residuo di Pearson", colour = NULL)
qmax <- floor(quantile(dd$y, 0.98))
w <- max(1, ceiling((qmax + 1) / min(45, max(8, nrow(dd) / 3))))
k <- 0:max(dd$y)
classe <- (k %/% w) * w
fr <- data.frame(k = rep(sort(unique(classe)), 2) + (w - 1) / 2,
                 n = c(tapply(tabulate(dd$y + 1, length(k)), classe, sum),
                       tapply(sapply(k, function(j) sum(dpois(j, mu))), classe, sum)),
                 tipo = factor(rep(c("Osservate", "Attese con Poisson"), each = length(unique(classe))),
                               c("Osservate", "Attese con Poisson")))
g3 <- ggplot(fr[fr$k <= qmax, ], aes(k, n, fill = tipo)) +
  geom_col(position = position_dodge(width = 0.8 * w), width = 0.75 * w) +
  scale_fill_manual(values = c("Osservate" = "#122D3B", "Attese con Poisson" = col_geo[2])) +
  labs(title = "Frequenze dei conteggi",
       subtitle = if (w == 1) "Unità con ciascun conteggio, osservate e attese" else
         paste("Unità per classi di", w, "valori di conteggio, osservate e attese"),
       x = "Terremoti per settore e giorno", y = "Unità", fill = NULL)
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
