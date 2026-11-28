# GeoStat Lab · Tessera e pianure di Aeria e: pendenze e risoluzione del modello del terreno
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
  # Fattore di aggregazione, in celle per lato
  fattore = 1,
  # Ordine delle operazioni
  ordine = "deriva",
  # Lato dei blocchi del bootstrap, in celle
  blocco = 1,
  # Seme riproducibile: Il seme determina le 999 repliche del bootstrap; medie e differenze osservate non dipendono dal seme.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Modello digitale del terreno: una riga per cella, ordinata per riga e colonna della griglia; ogni cella porta la zona e l'area.
o <- observations[order(observations$riga, observations$colonna), ]
nr <- max(o$riga)
nc <- max(o$colonna)
stopifnot(nrow(o) == nr * nc, !anyNA(o[, c("quota")]))
matrice <- function(v) matrix(v, nr, nc, byrow = TRUE)
base <- lapply(o[, c("quota"), drop = FALSE], matrice)
area <- matrice(o$area)
zona <- matrice(o$zona)

# Pendenza in gradi dalle differenze centrate della quota; le celle del margine restano senza valore.
deriva <- function(base, passo) {
  Q <- base$quota
  gx <- gy <- matrix(NA, nrow(Q), ncol(Q))
  gx[, 2:(ncol(Q) - 1)] <- (Q[, 3:ncol(Q)] - Q[, 1:(ncol(Q) - 2)]) / (2 * passo)
  gy[2:(nrow(Q) - 1), ] <- (Q[1:(nrow(Q) - 2), ] - Q[3:nrow(Q), ]) / (2 * passo)
  atan(sqrt(gx^2 + gy^2)) * 180 / pi
}

# Aggregazione a blocchi di k x k celle: media pesata con l'area per le grandezze, somma per l'area, zona
# più frequente per l'appartenenza. Le righe e le colonne che avanzano al margine vengono scartate.
k <- p$fattore
r <- (nr %/% k) * k
s <- (nc %/% k) * k
ir <- (row(area)[1:r, 1:s] - 1) %/% k + 1
ic <- (col(area)[1:r, 1:s] - 1) %/% k + 1
blocco <- function(M, w = area) {
  M <- M[1:r, 1:s]
  w <- w[1:r, 1:s]
  ok <- !is.na(M)
  den <- tapply(ifelse(ok, w, 0), list(ir, ic), sum)
  out <- tapply(ifelse(ok, M * w, 0), list(ir, ic), sum) / den
  out[den == 0] <- NA
  unname(out)
}
zona_k <- unname(tapply(zona[1:r, 1:s], list(ir, ic), function(z) names(which.max(table(z)))))
area_k <- unname(tapply(area[1:r, 1:s], list(ir, ic), sum))
uno <- area * 0 + 1
x_k <- blocco(matrice(o$x), uno)
y_k <- blocco(matrice(o$y), uno)
V <- if (p$ordine == "deriva") blocco(deriva(base, 200)) else deriva(lapply(base, blocco), 200 * k)

# Sintesi per zona con medie pesate per l'area. Il bootstrap estrae con reinserimento blocchi di
# p$blocco x p$blocco celle della griglia analizzata: con blocchi di una cella tratta le celle come
# indipendenti, con blocchi più grandi conserva la dipendenza fra celle vicine.
tab <- data.frame(x = as.vector(x_k), y = as.vector(y_k), v = as.vector(V), zona = as.vector(zona_k),
                  area = as.vector(area_k), id = paste((row(V) - 1) %/% p$blocco, (col(V) - 1) %/% p$blocco))
tab <- tab[!is.na(tab$v), ]
tab$id <- as.integer(factor(tab$id))
nb <- max(tab$id)
somma <- function(x, z) {
  sel <- tab$zona == z
  tapply(x[sel], factor(tab$id[sel], levels = seq_len(nb)), sum, default = 0)
}
pesata <- function(z) sum(somma(tab$v * tab$area, z)) / sum(somma(tab$area, z))
svA <- somma(tab$v * tab$area, "tessera")
saA <- somma(tab$area, "tessera")
svB <- somma(tab$v * tab$area, "pianure")
saB <- somma(tab$area, "pianure")
boot <- replicate(999, {
  b <- sample(nb, nb, replace = TRUE)
  sum(svA[b]) / sum(saA[b]) - sum(svB[b]) / sum(saB[b])
})
boot <- boot[is.finite(boot)]
ci <- quantile(boot, c(0.025, 0.975), names = FALSE)
metrics <- metric(
  "Celle analizzate" = nrow(tab),
  "Lato della cella [m]" = f(200 * k),
  "Media in tessera [°]" = f(pesata("tessera")),
  "Media in pianure [°]" = f(pesata("pianure")),
  "Differenza tessera meno pianure [°]" = f(pesata("tessera") - pesata("pianure")),
  "Limite inferiore al 95%" = f(ci[1]),
  "Limite superiore al 95%" = f(ci[2]),
  "Blocchi del bootstrap" = nb,
  "Media pesata per l’area [°]" = f(sum(tab$v * tab$area) / sum(tab$area)),
  "Media semplice delle celle [°]" = f(mean(tab$v)),
  "Area oltre 10° [%]" = f(100 * sum(tab$area[tab$v > 10]) / sum(tab$area))
)
data <- data.frame(x = tab$x, y = tab$y, zona = tab$zona, area = tab$area, valore = signif(tab$v, 4))

# Carta della grandezza derivata con i confini fra le zone, tracciati fra celle vicine di zona diversa;
# distribuzione per zona pesata con l'area; distribuzione bootstrap della differenza fra le due zone.
hx <- if (ncol(V) > 1) abs(x_k[1, 2] - x_k[1, 1]) else 1
hy <- if (nrow(V) > 1) abs(y_k[2, 1] - y_k[1, 1]) else 1
lato <- which(zona_k[, -ncol(V), drop = FALSE] != zona_k[, -1, drop = FALSE], arr.ind = TRUE)
sotto <- which(zona_k[-nrow(V), , drop = FALSE] != zona_k[-1, , drop = FALSE], arr.ind = TRUE)
bordi <- rbind(
  data.frame(x = x_k[lato] + hx / 2, xend = x_k[lato] + hx / 2,
             y = y_k[lato] - hy / 2, yend = y_k[lato] + hy / 2),
  data.frame(x = x_k[sotto] - hx / 2, xend = x_k[sotto] + hx / 2,
             y = y_k[sotto] - hy / 2, yend = y_k[sotto] - hy / 2))
g1 <- ggplot(tab, aes(x, y, fill = v)) + geom_raster() +
  geom_segment(data = bordi, aes(x = x, y = y, xend = xend, yend = yend), colour = "white", linewidth = 0.5,
               inherit.aes = FALSE) +
  scale_fill_gradientn(colours = c("#153F56", "#298C9C", "#B8CDB2", "#F1D889", "#AD542F"), name = NULL) +
  labs(title = "Pendenza fra tessera e pianure",
       subtitle = paste0("Cella di ", 200 * k, " m · ",
                         if (p$ordine == "deriva") "derivata poi aggregata" else "aggregata poi derivata"),
       x = "Est [m]", y = "Nord [m]") +
  theme(legend.position = "right", legend.key.height = unit(1.4, "cm"))
g2 <- ggplot(tab, aes(v, colour = zona, weight = area / ave(area, zona, FUN = sum))) +
  geom_density(linewidth = 1, bw = 1.2 * bw.nrd0(tab$v)) + scale_colour_manual(values = col_geo) +
  labs(title = "Distribuzione per zona", subtitle = "Densità pesata con l’area delle celle",
       x = "Pendenza [°]", y = "Densità")
g3 <- ggplot(data.frame(d = boot), aes(d)) + geom_histogram(bins = 30, fill = col_geo[1], colour = "#F5F6F3") +
  geom_vline(xintercept = ci, colour = col_geo[2], linetype = "dashed") +
  labs(title = "Bootstrap della differenza fra le zone",
       subtitle = paste("Blocchi di", p$blocco, "×", p$blocco, "celle ·", nb, "blocchi"),
       x = "tessera meno pianure [°]", y = "Repliche")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
