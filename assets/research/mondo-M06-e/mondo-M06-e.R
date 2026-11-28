# GeoStat Lab · Spessore del ghiaccio marino di Dione e: trivella e induzione elettromagnetica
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
  # Test
  test = "welch",
  # Ipotesi alternativa
  alternativa = "bilaterale",
  # Coppie di misure
  n = 20,
  # Seme riproducibile: Il seme determina le permutazioni e i campioni della stima della potenza.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Misure di spessore del ghiaccio in due gruppi, trivella e induzione; ogni sito è misurato con entrambi i metodi.
appaiato <- TRUE
d <- observations[order(observations$sito), ]
A_tutte <- d$spessore_m[d$metodo == "trivella"]
B_tutte <- d$spessore_m[d$metodo == "induzione"]
n <- min(p$n, length(A_tutte), length(B_tutte))
A <- A_tutte[seq_len(n)]
B <- B_tutte[seq_len(n)]
stopifnot(n >= 5)
direzione <- if (p$alternativa == "bilaterale") "two.sided" else "less"
diff_oss <- mean(B) - mean(A)

# Test scelto sulla differenza induzione meno trivella. La distribuzione di permutazione scambia a caso le
# etichette dei gruppi, oppure il segno delle differenze nelle coppie, e serve sia al test di
# permutazione sia al grafico della distribuzione sotto l'ipotesi nulla.
nulla <- replicate(2000, if (appaiato) mean((B - A) * sample(c(-1, 1), n, replace = TRUE)) else {
  z <- sample(c(A, B))
  mean(z[seq_len(n)]) - mean(z[-seq_len(n)])
})
p_perm <- switch(direzione,
  two.sided = (sum(abs(nulla) >= abs(diff_oss)) + 1) / 2001,
  greater = (sum(nulla >= diff_oss) + 1) / 2001,
  less = (sum(nulla <= diff_oss) + 1) / 2001)
risultato <- switch(p$test,
  welch = { t <- t.test(B, A, paired = appaiato, alternative = direzione); c(unname(t$statistic), t$p.value) },
  wilcoxon = { w <- wilcox.test(B, A, paired = appaiato, alternative = direzione, exact = FALSE); c(unname(w$statistic), w$p.value) },
  permutazione = c(diff_oss, p_perm))
ic <- t.test(B, A, paired = appaiato)$conf.int
effetto <- if (appaiato) mean(B - A) / sd(B - A) else diff_oss / sqrt((var(A) + var(B)) / 2)

# Potenza: 300 nuovi campioni di n misure per gruppo, estratti con reinserimento da tutte le misure
# disponibili, e quota di quelli in cui il test t rifiuta l'ipotesi nulla al livello 0,05.
rifiuti <- replicate(300, {
  i <- sample(length(A_tutte), n, replace = TRUE)
  j <- if (appaiato) i else sample(length(B_tutte), n, replace = TRUE)
  t.test(B_tutte[j], A_tutte[i], paired = appaiato, alternative = direzione)$p.value < 0.05
})
metrics <- metric(
  "Coppie di misure" = n,
  "Media trivella [m]" = f(mean(A), 4),
  "Media induzione [m]" = f(mean(B), 4),
  "Differenza delle medie [m]" = f(diff_oss, 3),
  "Intervallo al 95%, limite inferiore [m]" = f(ic[1], 3),
  "Intervallo al 95%, limite superiore [m]" = f(ic[2], 3),
  "Statistica del test" = f(risultato[1], 4),
  "Valore p" = format(risultato[2], digits = 3),
  "Dimensione dell’effetto" = f(effetto, 3),
  "Potenza stimata del test t" = f(mean(rifiuti), 3)
)
data <- data.frame(indice = seq_len(n), A = A, B = B)
names(data)[2:3] <- c("trivella", "induzione")

# Misure dei due gruppi, con le coppie unite da segmenti nel disegno appaiato, e distribuzione
# della differenza delle medie sotto l'ipotesi nulla, con il valore osservato.
lungo <- data.frame(gruppo = factor(rep(c("trivella", "induzione"), each = n), levels = c("trivella", "induzione")),
                    valore = c(A, B), coppia = rep(seq_len(n), 2))
g1 <- ggplot(lungo, aes(x = gruppo, y = valore)) +
  geom_boxplot(fill = col_geo[1], alpha = 0.25, outlier.shape = NA, width = 0.5)
if (appaiato) g1 <- g1 + geom_line(aes(group = coppia), colour = "grey60", alpha = 0.6)
g1 <- g1 + geom_point(aes(colour = gruppo), size = 2, alpha = 0.8,
                      position = if (appaiato) "identity" else position_jitter(width = 0.08, height = 0)) +
  scale_colour_manual(values = col_geo[c(2, 3)], guide = "none") +
  labs(title = "Spessore misurato nei siti con i due metodi", subtitle = paste(n, if (appaiato) "coppie" else "misure per gruppo", "· test", p$test),
       x = NULL, y = "Spessore del ghiaccio [m]")
g2 <- ggplot(data.frame(x = nulla), aes(x = x)) +
  geom_histogram(bins = 40, fill = col_geo[1], alpha = 0.7) +
  geom_vline(xintercept = diff_oss, colour = col_geo[2], linewidth = 1.2) +
  labs(title = "Distribuzione di permutazione", subtitle = "Differenza delle medie sotto l’ipotesi nulla; linea: valore osservato",
       x = "Differenza induzione meno trivella [m]", y = "Permutazioni")
plots <- list(g1, g2)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
