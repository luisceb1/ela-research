# Optional cross-check of published S1C and S1D. Supply CSV exports with headers.
# Usage: Rscript s1_table_audit.R S1C.csv S1D.csv
argv <- commandArgs(trailingOnly=TRUE)
stopifnot(length(argv)==2L)
r <- read.csv(argv[1],check.names=TRUE,stringsAsFactors=FALSE)
p <- read.csv(argv[2],check.names=TRUE,stringsAsFactors=FALSE)
stopifnot(all(c("gene_name","baseMean","log2FoldChange","lfcSE") %in% names(r)),
          all(c("gene_name","AVG.Log2.Ratio","Condition.Numerator",
                "Condition.Denominator","UniprotID","Ratio") %in% names(p)),
          grepl("peptid",names(p)[8],ignore.case=TRUE))
panel <- strsplit("AARS CARS DARS EPRS FARSA FARSB GARS HARS IARS KARS LARS MARS NARS QARS RARS SARS TARS VARS WARS YARS", " ")[[1]]
normal <- function(x) {
  x <- toupper(trimws(as.character(x)))
  i <- x %in% paste0(panel,"1")
  x[i] <- sub("1$","",x[i])
  x
}
unica <- function(x) !is.na(x) & grepl("^[A-Z0-9._-]+$",x) &
  !duplicated(x) & !duplicated(x,fromLast=TRUE)
p <- p[which(trimws(p$Condition.Numerator)=="TDP-43" &
             trimws(p$Condition.Denominator)=="Control"),,drop=FALSE]
r$gen <- normal(r$gene_name)
p$gen <- normal(p$gene_name)
p$pep <- as.numeric(p[[8]])
rr <- r[unica(r$gen),c("gen","baseMean","log2FoldChange","lfcSE")]
pp <- p[unica(p$gen),c("gen","AVG.Log2.Ratio","pep","UniprotID","Ratio")]
z <- merge(rr,pp,by="gen")
z <- z[with(z,is.finite(log2FoldChange)&is.finite(AVG.Log2.Ratio)&
            is.finite(baseMean)&baseMean>0&is.finite(pep)&pep>0),]
if (!nrow(z)) stop("No comparable genes")
z$ARN <- z$log2FoldChange
z$Prot <- z$AVG.Log2.Ratio
z$delta <- z$Prot-z$ARN
a <- z[z$gen=="AARS",]
tdp <- z[z$gen=="TARDBP",]
if (nrow(a)!=1L || !isTRUE(trimws(a$UniprotID)=="P49588") ||
    !isTRUE(abs(a$ARN+0.1779889)<1e-4 & abs(a$Prot+0.5554756)<1e-4 &
            abs(a$Ratio-2^a$Prot)<1e-4 & a$pep==45) ||
    nrow(tdp)!=1L || !isTRUE(tdp$ARN < -2 & tdp$Prot < -2))
  stop("Check contrast and reference IDs")
# Retain every window, including the original (2, 0.25).
b <- z[z$gen!="AARS",]
b$expr <- abs(log2(b$baseMean/a$baseMean))
b$cob <- abs(log2(b$pep/a$pep))
b$dif <- abs(b$ARN-a$ARN)
compara <- function(factor, ventana) {
  b$expr<=log2(factor) & b$cob<=log2(factor) & b$dif<=ventana
}
cerca <- compara(2,0.25)
d <- b$delta<=a$delta
p0 <- b$Prot<=a$Prot
stopifnot(nrow(b)==4888L,sum(cerca)==179L,sum(cerca & d)==2,
          sum(cerca & p0)==2,sum(cerca & d & p0)==1)
fam <- z[z$gen %in% panel,]
stopifnot(nrow(fam)==20L, identical(fam$gen[fam$delta<0],"AARS"),
          isTRUE(fam$UniprotID[fam$gen=="WARS"]=="P23381"))
print(z[z$gen %in% c(panel,b$gen[cerca & (d|p0)]),
        c("gen","UniprotID","ARN","Prot","delta","pep")],row.names=FALSE)
cat("factor window n delta protein both\n")
for (window in c(.125,.25,.5,Inf)) for (factor in c(1.5,2,3)) {
  ok <- compara(factor,window)
  cat(factor,window,sum(ok),sum(ok & d),sum(ok & p0),sum(ok & d & p0),"\n")
}
