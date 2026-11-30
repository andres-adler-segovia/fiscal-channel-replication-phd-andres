# =====================================================================
# 04_build_data.R — build the model-ready monthly US dataset (base R only)
# Reads only CSVs under probes/oil-shock-probe/ so it runs standalone in RStudio.
# Inputs : data/processed/kanzig_shock_monthly.csv  (Kanzig Monthly sheet, pre-extracted)
#          data/raw/fred/WTISPLC.csv , data/raw/us/{INDPRO,CPIAUCSL}.csv
# Output : data/processed/us_monthly_merged.csv  (loil,lip,lcpi,surprise,news_shock)
# =====================================================================
proj <- Sys.getenv("PROBE_DIR"); if (proj=="") proj <- "."
rd <- function(p){ x<-read.csv(file.path(proj,p)); x<-x[,1:2]; names(x)<-c("date","val")
  x$date<-as.Date(x$date); x$val<-as.numeric(x$val); x[!is.na(x$val),] }
k   <- read.csv(file.path(proj,"data/processed/kanzig_shock_monthly.csv")); k$date<-as.Date(k$date)
oil <- rd("data/raw/fred/WTISPLC.csv");             names(oil)[2]<-"oil"
ip  <- rd("data/raw/us/Industrial_Production_INDPRO.csv"); names(ip)[2]<-"ip"
cpi <- rd("data/raw/us/CPI_CPIAUCSL.csv");           names(cpi)[2]<-"cpi"
d <- Reduce(function(a,b) merge(a,b,by="date"), list(k[,c("date","surprise","news_shock")],oil,ip,cpi))
d <- d[d$date>=as.Date("1983-07-01") & d$date<=as.Date("2017-12-01"),]
d <- d[order(d$date),]
d$loil<-100*log(d$oil); d$lip<-100*log(d$ip); d$lcpi<-100*log(d$cpi)
write.csv(d, file.path(proj,"data/processed/us_monthly_merged.csv"), row.names=FALSE)
cat(sprintf("Built us_monthly_merged.csv: %s to %s, T=%d\n", min(d$date), max(d$date), nrow(d)))
