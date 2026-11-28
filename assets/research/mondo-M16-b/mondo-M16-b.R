# GeoStat Lab · I campi di noduli polimetallici della piana abissale di Talos b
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
  modello = "logistica",
  # Gruppi della validazione incrociata
  validazione = "casuale",
  # Scala delle variabili
  scala = "standard",
  # Soglia di probabilità per la classe noduli
  soglia = 0.5,
  # Seme riproducibile: Il seme determina la ripartizione dei siti nei gruppi casuali della validazione.
  seed = 2026
)
# Rende ripetibile la sequenza pseudocasuale.
set.seed(p$seed)

# Legge la copia locale documentata, senza interrogare servizi esterni.
observations <- read.csv("data.csv", stringsAsFactors=FALSE, check.names=FALSE)

# Stazioni fotografiche del fondale: coordinate in km, blocco spaziale, classe osservata e variabili esplicative.
# La classe positiva è noduli; ogni blocco forma un gruppo della validazione spaziale.
d <- observations
v <- c("profondita_m", "pendenza_gradi", "sedimentazione_mm_ka", "retrodiffusione_db")
stopifnot(all(c("x_km", "y_km", "blocco", "classe", v) %in% names(d)),
          all(d$classe %in% c("assenti", "noduli")), !anyNA(d[v]))
y <- as.integer(d$classe == "noduli")
X <- as.matrix(d[v])
nb <- length(unique(d$blocco))

# Modelli: regressione logistica, k vicini più prossimi e albero di classificazione (cart_fit, helper del
# laboratorio). Media e deviazione standard per la standardizzazione vengono dal solo insieme di stima.
adatta <- function(Xs, ys, Xt) {
  if (p$scala == "standard") {
    m <- colMeans(Xs)
    s <- apply(Xs, 2, sd)
    Xs <- scale(Xs, m, s)
    Xt <- scale(Xt, m, s)
  }
  if (p$modello == "logistica") {
    b <- glm.fit(cbind(1, Xs), ys, family = binomial())$coefficients
    return(plogis(drop(cbind(1, Xt) %*% b)))
  }
  if (startsWith(p$modello, "knn")) {
    k <- as.integer(sub("knn", "", p$modello))
    D <- outer(rowSums(Xt^2), rowSums(Xs^2), "+") - 2 * Xt %*% t(Xs)
    return(apply(D, 1, function(r) mean(ys[order(r)[seq_len(k)]])))
  }
  cart_predict(cart_fit(Xs, ys, depth = as.integer(sub("albero", "", p$modello)), minleaf = 5), Xt)
}

# Validazione incrociata con gruppi casuali e con i blocchi spaziali, lo stesso numero di gruppi; stima sul
# campione intero. Le metriche a soglia usano p$soglia; AUC e punteggio di Brier usano le probabilità.
valida <- function(gruppi) {
  prob <- numeric(length(y))
  for (g in unique(gruppi)) {
    t <- gruppi == g
    prob[t] <- adatta(X[!t, , drop = FALSE], y[!t], X[t, , drop = FALSE])
  }
  prob
}
casuale <- sample(rep(seq_len(nb), length.out = nrow(d)))
P <- list(stima = adatta(X, y, X), casuale = valida(casuale), spaziale = valida(d$blocco))
prob <- P[[p$validazione]]
bilanciata <- function(pr) 100 * (mean(pr[y == 1] >= p$soglia) + mean(pr[y == 0] < p$soglia)) / 2
auc <- function(pr) (sum(rank(pr)[y == 1]) - sum(y) * (sum(y) + 1) / 2) / (sum(y) * sum(1 - y))
classe <- prob >= p$soglia
metrics <- metric(
  "Siti" = nrow(d),
  "Prevalenza di noduli [%]" = f(100 * mean(y)),
  "Gruppi di validazione" = nb,
  "Accuratezza [%]" = f(100 * mean(classe == (y == 1))),
  "Accuratezza bilanciata [%]" = f(bilanciata(prob)),
  "Sensibilità [%]" = f(100 * mean(classe[y == 1])),
  "Specificità [%]" = f(100 * mean(!classe[y == 0])),
  "AUC" = f(auc(prob)),
  "Punteggio di Brier" = f(mean((prob - y)^2)),
  "Accuratezza bilanciata sul campione di stima [%]" = f(bilanciata(P$stima)),
  "Accuratezza bilanciata con validazione casuale [%]" = f(bilanciata(P$casuale)),
  "Accuratezza bilanciata con validazione spaziale [%]" = f(bilanciata(P$spaziale)),
  "AUC con validazione casuale" = f(auc(P$casuale)),
  "AUC con validazione spaziale" = f(auc(P$spaziale))
)
data <- data.frame(d[c("sito", "x_km", "y_km", "blocco", "classe")], probabilita = round(prob, 4),
                   esito = ifelse(classe == (y == 1), "Corretto", "Errato"))

# Mappa degli esiti nella validazione scelta con i numeri dei blocchi; curve ROC sul campione di stima e
# nelle due validazioni; probabilità previste per le due classi con la soglia.
centri <- aggregate(cbind(x_km, y_km) ~ blocco, data = d, FUN = mean)
g1 <- ggplot(data, aes(x_km, y_km)) +
  geom_text(data = centri, aes(label = blocco), colour = "grey75", size = 9, fontface = "bold") +
  geom_point(aes(colour = esito, shape = classe), size = 2.2) +
  scale_colour_manual(values = c("Corretto" = col_geo[1], "Errato" = col_geo[2])) + coord_equal() +
  labs(title = "Esiti della classificazione",
       subtitle = paste("Validazione", p$validazione, "· numeri: blocchi"), x = "Est [km]", y = "Nord [km]")
roc <- do.call(rbind, lapply(names(P), function(nm) {
  s <- sort(unique(c(-Inf, P[[nm]], Inf)), decreasing = TRUE)
  data.frame(curva = nm, fpr = sapply(s, function(t) mean(P[[nm]][y == 0] >= t)),
             tpr = sapply(s, function(t) mean(P[[nm]][y == 1] >= t)))
}))
roc$curva <- factor(roc$curva, c("stima", "casuale", "spaziale"),
                    c("Campione di stima", "Validazione casuale", "Validazione spaziale"))
g2 <- ggplot(roc, aes(fpr, tpr, colour = curva)) + geom_abline(colour = "grey70") + geom_path(linewidth = 1) +
  scale_colour_manual(values = c("#122D3B", col_geo[1], col_geo[2])) + coord_equal() +
  labs(title = "Curve ROC", subtitle = paste("Modello", p$modello), x = "Falsi positivi [frazione]",
       y = "Veri positivi [frazione]")
g3 <- ggplot(data, aes(probabilita, fill = classe)) +
  geom_histogram(breaks = seq(0, 1, 0.05), position = "identity", alpha = 0.55, colour = NA) +
  geom_vline(xintercept = p$soglia, linetype = "dashed", colour = "grey40") +
  scale_fill_manual(values = setNames(col_geo[1:2], c("assenti", "noduli"))) +
  labs(title = "Probabilità previste", subtitle = paste("Validazione", p$validazione, "· tratteggio: soglia"),
       x = "Probabilità di noduli", y = "Siti")
plots <- list(g1, g2, g3)


print(metrics, row.names=FALSE)
for (i in seq_along(plots)) {
  print(plots[[i]])
  ggsave(paste0("figura_",i,".pdf"),plots[[i]],width=9,height=5.5)
}
write.csv(data,"risultati.csv",row.names=FALSE)
