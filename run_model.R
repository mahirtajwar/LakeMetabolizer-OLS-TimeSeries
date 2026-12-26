#!/usr/bin/env Rscript
# SPDX-License-Identifier: GPL-2.0-or-later
# Run from repository root: Rscript run_model.R [all|fall|winter|spring|summer] [depth_m]
args <- commandArgs(trailingOnly=TRUE)
season <- if (length(args)) tolower(args[1]) else "all"
depth <- if (length(args) > 1L) as.numeric(args[2]) else 0.5
if (length(depth) != 1L || !is.finite(depth) || depth <= 0)
  stop("A positive finite mixing depth (m) is required.")
for (p in c("LakeMetabolizer","readxl")) {
  if (!requireNamespace(p, quietly=TRUE)) stop("Install package: ", p)
}
source("R/ols_timeseries.R")
inputs <- c(fall="Oct2024", winter="Feb2025", spring="Apr2025", summer="Jul2025")
suffix <- c(fall="Fall24", winter="Winter25", spring="Spring25", summer="Summer25")
if (!season %in% c("all", names(inputs))) stop("Invalid season.")
seasons <- if (season=="all") names(inputs) else season
dir.create("outputs", showWarnings=FALSE)
for (s in seasons) {
  f <- file.path("data","inputs",paste0("ERA5_StephensLake_Weather_",inputs[[s]],"_WithUnits.xlsx"))
  result <- run_campaign(f, mix_depth_m=depth)
  daily <- result$metabolism
  daily$datetime <- format(daily$datetime, "%Y-%m-%d %H:%M:%S", tz="UTC")
  # Historical scaling, preserved numerically. Explicit units in new outputs.
  names(daily) <- c("datetime","GPP_mgO2_L_d","ER_mgO2_L_d","NEP_mgO2_L_d","KO2_m_d")
  write.csv(daily, file.path("outputs",paste0("daily_normalized_",suffix[[s]],".csv")),row.names=FALSE)
  hourly <- daily
  hourly[,2:4] <- hourly[,2:4]/24
  names(hourly)[2:4] <- c("GPP_mgO2_L_h","ER_mgO2_L_h","NEP_mgO2_L_h")
  write.csv(hourly, file.path("outputs",paste0("hourly_rates_",suffix[[s]],".csv")),row.names=FALSE)
  message(s, ": ", nrow(daily), " interval estimates (mixing depth ", depth, " m)")
}
writeLines(capture.output(sessionInfo()), "outputs/sessionInfo.txt")
