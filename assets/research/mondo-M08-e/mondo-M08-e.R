# GeoStat Lab · Morfometria dei bacini idrografici di Ione e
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
  # Variabili incluse
  variabili = "tutte",
  # Preparazione delle variabili
  trasformazione = "log",
  # Metodo di raggruppamento
  metodo = "kmedie",
  # Numero di gruppi
  k = 2,
  # Seme riproducibile: Il seme fissa le partenze casuali di k-medie; le componenti principali e il legame di Ward non dipendono dal seme.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Bacini idrografici: la colonna classe (substrato del bacino letto sulla carta geologica) resta fuori dall'analisi e serve soltanto al
# confronto finale. Nella preparazione logaritmica le variabili positive e asimmetriche passano ai log10.
v <- if (p$variabili == "tutte") c("area_km2", "lunghezza_km", "rilievo_m", "densita_drenaggio", "frequenza_aste", "integrale_ipsometrico", "circolarita") else c("densita_drenaggio", "frequenza_aste", "integrale_ipsometrico", "circolarita")
logv <- intersect(v, c("area_km2", "lunghezza_km", "rilievo_m", "densita_drenaggio", "frequenza_aste"))
X <- as.matrix(observations[, v])
stopifnot(!anyNA(X), all(X[, logv] > 0))
if (p$trasformazione == "log") X[, logv] <- log10(X[, logv])
Z <- scale(X, center = TRUE, scale = p$trasformazione != "originali")

# Componenti principali della matrice preparata. Il segno di ogni componente è arbitrario: lo si fissa
# in modo che la variabile con il peso maggiore in valore assoluto abbia peso positivo.
pca <- prcomp(Z, center = FALSE, scale. = FALSE)
segno <- apply(pca$rotation, 2, function(r) sign(r[which.max(abs(r))]))
pca$rotation <- sweep(pca$rotation, 2, segno, `*`)
pca$x <- sweep(pca$x, 2, segno, `*`)
quota <- 100 * pca$sdev^2 / sum(pca$sdev^2)
principale <- function(j) rownames(pca$rotation)[which.max(abs(pca$rotation[, j]))]

# Gruppi nello spazio completo della matrice preparata: k-medie con 25 partenze oppure legame di Ward.
gruppo <- if (p$metodo == "kmedie") kmeans(Z, centers = p$k, nstart = 25)$cluster else
  cutree(hclust(dist(Z), method = "ward.D2"), k = p$k)
gruppo <- rank(tapply(pca$x[, 1], gruppo, mean))[gruppo]

# Silhouette: per ogni campione confronta la distanza media dal proprio gruppo (a) con quella dal gruppo
# vicino più prossimo (b). L'indice di Rand corretto misura l'accordo con la classe di campo.
D <- as.matrix(dist(Z))
sil <- sapply(seq_len(nrow(Z)), function(i) {
  propri <- gruppo == gruppo[i] & seq_len(nrow(Z)) != i
  if (!any(propri)) return(0)
  a <- mean(D[i, propri])
  b <- min(tapply(D[i, gruppo != gruppo[i]], gruppo[gruppo != gruppo[i]], mean))
  (b - a) / max(a, b)
})
coppie <- function(x) sum(x * (x - 1) / 2)
tab <- table(observations$classe, gruppo)
attese <- coppie(rowSums(tab)) * coppie(colSums(tab)) / coppie(nrow(Z))
ari <- (coppie(tab) - attese) / ((coppie(rowSums(tab)) + coppie(colSums(tab))) / 2 - attese)

# Risultati: quota di varianza delle componenti, variabili dominanti, gruppi e accordo con le classi.
nomi <- c(log = "logaritmi standardizzati", standard = "valori standardizzati",
          originali = "valori originali centrati")
metrics <- metric(
  "Campioni" = nrow(Z),
  "Variabili usate" = ncol(Z),
  "Trasformazione" = nomi[[p$trasformazione]],
  "Varianza di PC1 [%]" = f(quota[1]),
  "Varianza di PC1 e PC2 [%]" = f(sum(quota[1:2])),
  "Componenti per l’80% della varianza" = which(cumsum(quota) >= 80)[1],
  "Variabile principale di PC1" = principale(1),
  "Peso della variabile principale di PC1" = f(max(abs(pca$rotation[, 1]))),
  "Variabile principale di PC2" = principale(2),
  "Metodo di raggruppamento" = c(kmedie = "k-medie", ward = "legame di Ward")[[p$metodo]],
  "Numerosità dei gruppi" = paste(as.vector(table(gruppo)), collapse = ", "),
  "Silhouette media" = f(mean(sil)),
  "Indice di Rand corretto" = f(ari)
)
data <- data.frame(campione = observations$campione, classe = observations$classe, PC1 = round(pca$x[, 1], 3),
                   PC2 = round(pca$x[, 2], 3), gruppo = gruppo, silhouette = round(sil, 3))

# Piano delle prime due componenti con le direzioni delle variabili; tabella fra classi e gruppi;
# profilo dei gruppi come media standardizzata di ciascuna variabile.
sc <- data.frame(pca$x[, 1:2], gruppo = factor(gruppo), classe = observations$classe)
lunghezza <- 0.9 * max(abs(pca$x[, 1:2]))
frecce <- data.frame(var = rownames(pca$rotation), x = lunghezza * pca$rotation[, 1],
                     y = lunghezza * pca$rotation[, 2])
# Etichette sfalsate in verticale quando si sovrapporrebbero: la larghezza stimata dipende dal numero
# di caratteri del nome.
frecce$lx <- 1.15 * frecce$x
frecce$ly <- 1.15 * frecce$y
passo <- 0.08 * diff(range(c(pca$x[, 2], frecce$ly)))
carattere <- 0.011 * diff(range(c(pca$x[, 1], frecce$lx)))
for (i in seq_len(nrow(frecce))[-1]) {
  prima <- seq_len(i - 1)
  larghe <- abs(frecce$lx[prima] - frecce$lx[i]) <
    carattere * (nchar(frecce$var[prima]) + nchar(frecce$var[i])) / 2
  while (any(larghe & abs(frecce$ly[prima] - frecce$ly[i]) < passo)) frecce$ly[i] <- frecce$ly[i] - passo
}
g1 <- ggplot(sc, aes(PC1, PC2)) +
  geom_hline(yintercept = 0, colour = "grey75") + geom_vline(xintercept = 0, colour = "grey75") +
  geom_point(aes(colour = gruppo, shape = classe), size = 2.6, alpha = 0.85) +
  geom_segment(data = frecce, aes(x = 0, y = 0, xend = x, yend = y), inherit.aes = FALSE,
               arrow = arrow(length = unit(0.18, "cm")), colour = "#273E4A") +
  geom_label(data = frecce, aes(x = lx, y = ly, label = var), inherit.aes = FALSE,
             size = 4.3, label.size = 0, fill = "#F5F6F3", alpha = 0.8) +
  scale_colour_manual(values = col_geo) +
  labs(title = "Bacini idrografici nel piano delle componenti",
       subtitle = sprintf("PC1 %.0f%% e PC2 %.0f%% della varianza · colore: gruppo, forma: classe",
                          quota[1], quota[2]),
       x = sprintf("PC1 (%.0f%%)", quota[1]), y = sprintf("PC2 (%.0f%%)", quota[2])) +
  guides(colour = guide_legend(nrow = 1), shape = guide_legend(nrow = 2))
ct <- as.data.frame(tab)
names(ct) <- c("classe", "gruppo", "n")
g2 <- ggplot(ct, aes(gruppo, classe, fill = n)) + geom_tile(colour = "#F5F6F3", linewidth = 1) +
  geom_text(aes(label = n), size = 5.5, colour = ifelse(ct$n > max(ct$n) / 2, "white", "#122D3B")) +
  scale_fill_gradient(low = "#E3ECEA", high = col_geo[1], limits = c(0, max(ct$n)), guide = "none") +
  labs(title = "Classi di campo e gruppi", subtitle = paste("Indice di Rand corretto", f(ari, 2)),
       x = "Gruppo", y = NULL)
prof <- aggregate(as.data.frame(scale(X)), list(gruppo = gruppo), mean)
prof <- data.frame(gruppo = factor(rep(prof$gruppo, ncol(X))),
                   variabile = factor(rep(colnames(X), each = nrow(prof)), levels = rev(colnames(X))),
                   media = unlist(prof[, -1], use.names = FALSE))
g3 <- ggplot(prof, aes(gruppo, variabile, fill = media)) + geom_tile(colour = "#F5F6F3", linewidth = 1) +
  geom_text(aes(label = sprintf("%.1f", round(media, 1) + 0)), size = 4.6) +
  scale_fill_gradient2(low = col_geo[1], mid = "#F5F6F3", high = col_geo[2], midpoint = 0, guide = "none") +
  labs(title = "Profilo dei gruppi", subtitle = "Media standardizzata di ogni variabile",
       x = "Gruppo", y = NULL)
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
