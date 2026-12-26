# SPDX-License-Identifier: GPL-2.0-or-later
# Run after Rscript run_model.R all 0.5
suffixes <- c("Fall24","Winter25","Spring25","Summer25")
parse_clock <- function(x) {
  ret <- as.POSIXct(rep(NA_character_, length(x)), tz="UTC")
  for (fmt in c("%Y-%m-%d %H:%M:%S","%m/%d/%Y %H:%M","%m/%d/%Y","%Y-%m-%d")) {
    miss <- is.na(ret)
    ret[miss] <- as.POSIXct(x[miss], format=fmt, tz="UTC")
  }
  ret
}
for (s in suffixes) {
  ref <- read.csv(file.path("data","reference_outputs",paste0("GPP_ER_NEP_",s,".csv")))
  actual <- read.csv(file.path("outputs",paste0("daily_normalized_",s,".csv")))
  hourly <- read.csv(file.path("outputs",paste0("hourly_rates_",s,".csv")))
  stopifnot(nrow(actual)==48L, nrow(ref)==48L, nrow(hourly)==48L,
            all(as.numeric(parse_clock(ref$datetime))==as.numeric(parse_clock(actual$datetime))),
            max(abs(as.matrix(ref[,2:5])-as.matrix(actual[,2:5]))) < 1e-6,
            max(abs(as.matrix(hourly[,2:4])*24-as.matrix(actual[,2:4]))) < 1e-6)
  cat(s, "passed\n")
}
