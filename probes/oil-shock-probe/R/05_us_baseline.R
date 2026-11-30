# =====================================================================
# 05_us_baseline.R  —  OIL-SHOCK PROBE, Step 5 baseline (one country: US)
# Reproduces Kanzig (2021) oil-supply-shock IRFs for US IP & CPI using his
# OPEC surprise series as an EXTERNAL INSTRUMENT in a small monthly proxy-SVAR.
# Base R only (no CRAN packages). Shock normalized to a +10% oil-price impact.
# Input : data/processed/us_monthly_merged.csv  (built from raw by 04_build_data)
# Output: output/figures/us_baseline_irf.png , output/tables/us_baseline_irf.csv
# =====================================================================
proj <- Sys.getenv("PROBE_DIR"); if (proj=="") proj <- "."   # set PROBE_DIR or run from probe root
d  <- read.csv(file.path(proj,"data/processed/us_monthly_merged.csv"))
Y  <- as.matrix(d[,c("loil","lip","lcpi")]); z <- d$surprise
n<-3; p<-12; H<-48; Tn<-nrow(Y)
Xl <- do.call(cbind, lapply(1:p, function(i) Y[(p-i+1):(Tn-i),]))
X  <- cbind(1,Xl); Yd<-Y[(p+1):Tn,]; zc<-z[(p+1):Tn]
B  <- solve(t(X)%*%X, t(X)%*%Yd); U<-Yd-X%*%B
zc_<- zc-mean(zc)
s  <- (t(U)%*%zc_)/length(zc_); b<-s/s[1]            # external-instrument impact vector
# first-stage F
fit<-lm(U[,1]~zc_); F<-summary(fit)$fstatistic[1]
b10<-b*10                                            # +10% oil normalization
irf_fun<-function(B,b10){
  A<-t(B[-1,]); comp<-matrix(0,n*p,n*p); comp[1:n,]<-A
  comp[(n+1):(n*p),1:(n*(p-1))]<-diag(n*(p-1))
  st<-rep(0,n*p); st[1:n]<-b10; out<-matrix(0,H+1,n)
  for(h in 1:(H+1)){ out[h,]<-st[1:n]; st<-comp%*%st }; out }
irf<-irf_fun(B,b10)
set.seed(0); Rr<-500; store<-array(0,c(Rr,H+1,n))
for(r in 1:Rr){ e<-sample(c(-1,1),Tn-p,TRUE); Yb<-X%*%B+U*e
  Bb<-solve(t(X)%*%X,t(X)%*%Yb); Ub<-Yb-X%*%Bb
  sb<-(t(Ub)%*%zc_)/length(zc_); bb<-sb/sb[1]*10
  store[r,,]<-irf_fun(Bb,bb) }
lo<-apply(store,c(2,3),quantile,.16); hi<-apply(store,c(2,3),quantile,.84)
nm<-c("Oil price","US IP","US CPI")
cat(sprintf("first-stage F = %.1f\n",F))
for(j in 1:n){ k<-which.max(abs(irf[,j]))
  cat(sprintf("  %-10s peak %+.2f%% at h=%dm | h12 %+.2f | h24 %+.2f\n",nm[j],irf[k,j],k-1,irf[13,j],irf[25,j])) }
write.csv(data.frame(h=0:H,oil=irf[,1],ip=irf[,2],cpi=irf[,3],
  ip_lo=lo[,2],ip_hi=hi[,2],cpi_lo=lo[,3],cpi_hi=hi[,3]),
  file.path(proj,"output/tables/us_baseline_irf_R.csv"),row.names=FALSE)
png(file.path(proj,"output/figures/us_baseline_irf_R.png"),width=1100,height=340)
par(mfrow=c(1,3))
for(j in 1:n){ plot(0:H,irf[,j],type="n",ylim=range(lo[,j],hi[,j]),main=nm[j],xlab="months",ylab="% to +10% oil")
  polygon(c(0:H,H:0),c(lo[,j],rev(hi[,j])),col=rgb(.27,.51,.71,.25),border=NA)
  abline(h=0,col="grey40"); lines(0:H,irf[,j],col="navy",lwd=2) }
dev.off()
cat("Saved R outputs.\n")
