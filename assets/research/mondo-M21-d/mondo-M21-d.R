# GeoStat Lab · Cicatrici da caduta massi negli alberi di un bosco di Pistis d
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
  # Distribuzione a priori
  priori = "analoghi",
  # Peso delle unità analoghe
  peso = 1,
  # Calcolo della distribuzione a posteriori
  metodo = "coniugata",
  # Iterazioni dell’algoritmo di Metropolis
  iterazioni = 5000,
  # Seme riproducibile: Il seme fissa i numeri casuali dell’algoritmo di Metropolis; con la forma chiusa e con la griglia i risultati restano invariati.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Alberi con cicatrici da caduta massi nei boschi di versante: per ogni unità il numero di alberi con cicatrici da caduta massi negli ultimi 50 anni e il numero di alberi campionati; la colonna fonte distingue le unità analoghe dalle locali.
d <- observations
stopifnot(all(c("alberi_con_cicatrici", "alberi_campionati", "fonte") %in% names(d)), all(d$alberi_con_cicatrici >= 0), all(d$alberi_campionati > 0),
          all(d$fonte %in% c("analogo", "locale")), any(d$fonte == "locale"), sum(d$fonte == "analogo") >= 3)
tasso <- "proporzione" == "tasso"
if (!tasso) stopifnot(all(d$alberi_con_cicatrici <= d$alberi_campionati))
an <- d[d$fonte == "analogo", ]
k <- sum(d$alberi_con_cicatrici[d$fonte == "locale"])
n <- sum(d$alberi_campionati[d$fonte == "locale"])

# Distribuzione a priori uniforme, di Jeffreys oppure ricavata dalle unità analoghe con il metodo dei
# momenti: la varianza fra le unità è quella delle stime al netto della varianza media di campionamento, e il
# peso moltiplica entrambi i parametri. La distribuzione a posteriori coniugata somma i dati locali.
r <- an$alberi_con_cicatrici / an$alberi_campionati
m <- mean(r)
v <- max(var(r) - mean(if (tasso) m / an$alberi_campionati else m * (1 - m) / an$alberi_campionati), 0.1 * var(r))
if (p$priori == "analoghi") {
  if (tasso) {
    a0 <- m^2 / v
    b0 <- m / v
  } else {
    s <- m * (1 - m) / min(v, 0.9 * m * (1 - m)) - 1
    a0 <- m * s
    b0 <- (1 - m) * s
  }
  a0 <- p$peso * a0
  b0 <- p$peso * b0
} else {
  a0 <- if (p$priori == "uniforme") 1 else 0.5
  b0 <- if (tasso) 0 else a0
}
a1 <- a0 + k
b1 <- b0 + if (tasso) n else n - k
media_esatta <- if (tasso) a1 / b1 else a1 / (a1 + b1)

# Calcolo della distribuzione a posteriori in forma chiusa, su una griglia di 2000 valori oppure con
# l'algoritmo di Metropolis sul logaritmo del tasso o sul logit della proporzione; le stesse grandezze
# derivano poi dalla distribuzione ottenuta: media, intervallo al 95%, probabilità oltre la soglia e
# distribuzione predittiva degli eventi in 5 nuovi alberi.
lpriori <- function(t) (a0 - 1) * log(t) + if (tasso) -b0 * t else (b0 - 1) * log(1 - t)
lverosim <- function(t) k * log(t) + if (tasso) -n * t else (n - k) * log(1 - t)
pred <- function(j, a, b, mm) if (tasso) dnbinom(j, size = a, prob = b / (b + mm)) else
  exp(lchoose(mm, j) + lbeta(j + a, mm - j + b) - lbeta(a, b))
verosim_futuro <- function(j, t) if (tasso) dpois(j, t * 5) else dbinom(j, 5, t)
jmax <- if (tasso) qnbinom(0.999, size = a1, prob = b1 / (b1 + 5)) + 1 else 5
accettazione <- NA_real_
if (p$metodo == "coniugata") {
  media <- media_esatta
  lim <- if (tasso) qgamma(c(0.025, 0.975), a1, b1) else qbeta(c(0.025, 0.975), a1, b1)
  oltre <- if (tasso) pgamma(0.3, a1, b1, lower.tail = FALSE) else pbeta(0.3, a1, b1, lower.tail = FALSE)
  pf <- pred(0:jmax, a1, b1, 5)
} else {
  if (p$metodo == "griglia") {
    th <- (seq_len(2000) - 0.5) / 2000 * if (tasso) qgamma(0.99999, a1, b1) * 1.2 else 1
    lp <- lpriori(th) + lverosim(th)
    w <- exp(lp - max(lp))
    w <- w / sum(w)
    cdf <- cumsum(w)
    lim <- th[c(which(cdf >= 0.025)[1], which(cdf >= 0.975)[1])]
  } else {
    da_z <- function(z) if (tasso) exp(z) else plogis(z)
    lz <- function(z) lpriori(da_z(z)) + lverosim(da_z(z)) + if (tasso) z else log(da_z(z) * (1 - da_z(z)))
    passo <- 2.4 * sqrt(if (tasso) 1 / a1 else 1 / a1 + 1 / b1)
    z <- numeric(p$iterazioni)
    z[1] <- if (tasso) log((k + 0.5) / n) else qlogis((k + 0.5) / (n + 1))
    l_att <- lz(z[1])
    acc <- 0
    for (i in 2:p$iterazioni) {
      prop <- z[i - 1] + rnorm(1, 0, passo)
      l_prop <- lz(prop)
      if (log(runif(1)) < l_prop - l_att) {
        z[i] <- prop
        l_att <- l_prop
        acc <- acc + 1
      } else z[i] <- z[i - 1]
    }
    th <- da_z(z[-seq_len(p$iterazioni %/% 10)])
    w <- rep(1 / length(th), length(th))
    lim <- as.numeric(quantile(th, c(0.025, 0.975)))
    accettazione <- acc / (p$iterazioni - 1)
  }
  media <- sum(w * th)
  oltre <- sum(w[th > 0.3])
  pf <- sapply(0:jmax, function(j) sum(w * verosim_futuro(j, th)))
}
pf_puntuale <- verosim_futuro(0:jmax, k / n)
conflitto <- NA_real_
if (p$priori == "analoghi") {
  coda <- if (tasso) c(pnbinom(k - 1, size = a0, prob = b0 / (b0 + n), lower.tail = FALSE),
                       pnbinom(k, size = a0, prob = b0 / (b0 + n))) else
    c(sum(pred(k:n, a0, b0, n)), sum(pred(0:k, a0, b0, n)))
  conflitto <- min(1, 2 * min(coda))
}
metrics <- metric(
  "Unità analoghe" = nrow(an),
  "Alberi con cicatrici nel bosco locale" = k,
  "Alberi campionati nel bosco locale" = n,
  "Stima di massima verosimiglianza [frazione]" = f(k / n),
  "Media a priori [frazione]" = f(if (tasso) a0 / b0 else a0 / (a0 + b0)),
  "Informazione a priori equivalente [alberi]" = f(if (tasso) b0 else a0 + b0),
  "Media a posteriori [frazione]" = f(media),
  "Limite inferiore al 95%" = f(lim[1]),
  "Limite superiore al 95%" = f(lim[2]),
  "Probabilità a posteriori oltre una frazione di 0,3" = f(oltre),
  "Probabilità di almeno un albero con cicatrici in 5 nuovi alberi" = f(1 - pf[1]),
  "Stessa probabilità con la stima puntuale" = f(1 - pf_puntuale[1]),
  "Probabilità a priori di un risultato così estremo" = if (is.finite(conflitto) && conflitto < 0.001) "< 0.001" else
    f(conflitto, 2),
  "Scarto dalla media esatta [%]" = f(round(100 * (media - media_esatta) / media_esatta, 3) + 0, 2),
  "Tasso di accettazione" = f(accettazione, 2)
)
data <- data.frame(d, stima = round(d$alberi_con_cicatrici / d$alberi_campionati, 5))

# Distribuzioni a priori, verosimiglianza normalizzata e distribuzione a posteriori con l'intervallo al 95%;
# stime delle unità analoghe e dell'unità locale con intervalli di Jeffreys; distribuzione predittiva degli
# eventi in 5 nuovi alberi confrontata con quella della stima puntuale.
dens <- function(x, a, b) if (tasso) dgamma(x, a, b) else dbeta(x, a, b)
qq <- function(q, a, b) if (tasso) qgamma(q, a, b) else qbeta(q, a, b)
propria <- b0 > 0
xmax <- max(qq(0.999, a1, b1), qq(0.999, k + 1, if (tasso) n else n - k + 1),
            if (propria) qq(0.99, a0, b0) else 0)
if (!tasso) xmax <- min(1, xmax)
xs <- seq(xmax / 400, xmax, length.out = 400)
curve <- data.frame(x = rep(xs, 3), y = c(dens(xs, a1, b1), dens(xs, k + 1, if (tasso) n else n - k + 1),
                                          if (propria) dens(xs, a0, b0) else rep(NA, length(xs))),
                    curva = factor(rep(c("A posteriori", "Verosimiglianza normalizzata", "A priori"), each = length(xs)),
                                   c("A priori", "Verosimiglianza normalizzata", "A posteriori")))
ytop <- 1.1 * max(curve$y[curve$x >= 0.03 * xmax], na.rm = TRUE)
area <- data.frame(x = xs[xs >= lim[1] & xs <= lim[2]])
area$y <- dens(area$x, a1, b1)
g1 <- ggplot(curve[!is.na(curve$y), ], aes(x, y, colour = curva)) +
  geom_area(data = area, aes(x, y), inherit.aes = FALSE, fill = "#122D3B", alpha = 0.15)
if (p$metodo == "metropolis") g1 <- g1 + geom_histogram(data = data.frame(x = th), aes(x, after_stat(density)),
                                                        inherit.aes = FALSE, bins = 60, fill = col_geo[3], alpha = 0.35)
g1 <- g1 + geom_line(linewidth = 1.05) + coord_cartesian(ylim = c(0, ytop)) +
  scale_colour_manual(values = c("A priori" = col_geo[1], "Verosimiglianza normalizzata" = col_geo[2],
                                 "A posteriori" = "#122D3B"), drop = FALSE) +
  labs(title = "Dalla distribuzione a priori a quella a posteriori",
       subtitle = paste0("Distribuzione a priori ", c(uniforme = "uniforme", jeffreys = "di Jeffreys",
                                                      analoghi = "dalle unità analoghe")[[p$priori]],
                         if (!propria) ", impropria e non disegnata" else "", " · ",
                         c(coniugata = "forma chiusa", griglia = "griglia", metropolis = "Metropolis")[[p$metodo]],
                         " · area: intervallo al 95%"),
       x = "Frazione di alberi con cicatrici", y = "Densità", colour = NULL)
ints <- function(y, nn) if (tasso) qgamma(c(0.025, 0.975), y + 0.5, nn) else qbeta(c(0.025, 0.975), y + 0.5, nn - y + 0.5)
fo <- data.frame(unita = an$bosco, stima = r, t(sapply(seq_len(nrow(an)), function(i) ints(an$alberi_con_cicatrici[i], an$alberi_campionati[i]))),
                 tipo = "Unità analoghe")
names(fo)[3:4] <- c("inf", "sup")
fo <- fo[order(fo$stima), ]
fo <- rbind(fo, data.frame(unita = "Unità locale: dati", stima = k / n, inf = ints(k, n)[1], sup = ints(k, n)[2],
                           tipo = "Dati locali"),
            data.frame(unita = "Unità locale: a posteriori", stima = media, inf = lim[1], sup = lim[2], tipo = "A posteriori"))
fo$unita <- factor(fo$unita, fo$unita)
g2 <- ggplot(fo, aes(stima, unita, colour = tipo))
if (propria) g2 <- g2 + annotate("rect", xmin = qq(0.025, a0, b0), xmax = qq(0.975, a0, b0), ymin = -Inf, ymax = Inf,
                                 fill = col_geo[1], alpha = 0.12)
g2 <- g2 + geom_errorbar(aes(xmin = inf, xmax = sup), width = 0, orientation = "y") + geom_point(size = 2.2) +
  scale_colour_manual(values = c("Unità analoghe" = col_geo[6], "Dati locali" = col_geo[2], "A posteriori" = "#122D3B")) +
  labs(title = "Unità analoghe e unità locale",
       subtitle = paste("Intervalli di Jeffreys al 95%", if (propria) "· fascia: 95% a priori" else ""),
       x = "Frazione di alberi con cicatrici", y = NULL, colour = NULL)
pr <- data.frame(j = rep(0:jmax, 2), prob = c(pf, pf_puntuale),
                 tipo = factor(rep(c("Predittiva a posteriori", "Stima puntuale"), each = jmax + 1),
                               c("Predittiva a posteriori", "Stima puntuale")))
pr <- pr[pr$j <= max(1, which(cumsum(pf) >= 0.995)[1] - 1, which(cumsum(pf_puntuale) >= 0.995)[1] - 1), ]
g3 <- ggplot(pr, aes(j, prob, fill = tipo)) + geom_col(position = position_dodge(width = 0.8), width = 0.75) +
  scale_fill_manual(values = c("Predittiva a posteriori" = "#122D3B", "Stima puntuale" = col_geo[2])) +
  scale_x_continuous(breaks = function(l) unique(round(pretty(l)))) +
  labs(title = "Eventi attesi in 5 nuovi alberi", subtitle = "Probabilità di ciascun numero di eventi",
       x = "Alberi con cicatrici fra 5 nuovi alberi", y = "Probabilità", fill = NULL)
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
