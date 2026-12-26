# SPDX-License-Identifier: GPL-2.0-or-later
# Adapted from LakeMetabolizer's metab.ols() and the original Stephens Lake
# seasonal notebooks. Credit: Winslow, Zwart, Batt, Dugan, Woolway, Corman,
# Hanson, Read and LakeMetabolizer contributors.
# Upstream: https://github.com/GLEON/LakeMetabolizer
# Winslow et al. (2016), https://doi.org/10.1080/IW-6.4.883
#
# The interval-specific GPP/R/NEP calculation is the original adaptation.
# The portable runner replaces a session-dependent depth object with an explicit
# parameter; the historical default (0.5 m) was independently reconstructed
# from the supplied inputs/outputs. Outputs are day-normalized, indexed hourly.
ols_timeseries <- function(datetime, do.obs, do.sat, k.gas, z.mix, irr, wtr) {
  nobs <- length(do.obs)
  stopifnot(nobs >= 3L, length(datetime) == nobs,
            all(vapply(list(do.sat,k.gas,z.mix,irr,wtr), length, integer(1)) == nobs),
            all(is.finite(c(do.obs,do.sat,k.gas,z.mix,irr,wtr))),
            all(z.mix > 0), all(wtr > 0))
  dt_days <- as.numeric(diff(datetime), units = "days")
  if (any(!is.finite(dt_days)) || any(dt_days <= 0) ||
      max(abs(dt_days - dt_days[1])) > 1e-9)
    stop("Time steps must be positive and equally spaced.")
  freq <- round(1 / dt_days[1])
  if (abs(freq * dt_days[1] - 1) > 1e-8)
    stop("Observations per day must be an integer.")
  do.diff <- diff(do.obs)
  inst_flux <- (k.gas / freq) * (do.sat - do.obs)
  noflux.do.diff <- do.diff - inst_flux[-nobs] / z.mix[-nobs]
  lntemp <- log(wtr)
  mod <- lm(noflux.do.diff ~ irr[-nobs] + lntemp[-nobs] - 1)
  if (mod$rank != 2L) stop("Rank-deficient OLS fit.")
  rho <- coef(mod)[2]
  iota <- coef(mod)[1]
  mm <- model.matrix(mod)
  gpp <- iota * mm[,1] * freq
  resp <- rho * mm[,2] * freq
  nep <- gpp + resp
  list(model = mod,
       metabolism = data.frame(datetime = datetime[-1], GPP = unname(gpp),
                               R = unname(resp), NEP = unname(nep),
                               KO2 = k.gas[-nobs]))
}

run_campaign <- function(input_file, mix_depth_m = 0.5) {
  x <- readxl::read_excel(input_file)
  needed <- c("datetime","doobs_0.5","wtr_0.5","wnd_2.0","par")
  if (!all(needed %in% names(x))) stop("Missing required input columns.")
  # Preserve the workbook clock labels. Reading XLSX dates as UTC is a
  # computational convention, not verification of the historical field timezone.
  datetime <- as.POSIXct(x$datetime, tz = "UTC")
  stopifnot(length(datetime) == 49L, all(!is.na(datetime)),
            all(abs(as.numeric(diff(datetime), units="hours") - 1) < 1e-9))
  wtr <- x[["wtr_0.5"]]
  u10 <- LakeMetabolizer::wind.scale.base(x[["wnd_2.0"]], 2)
  k600 <- LakeMetabolizer::k.cole.base(u10)
  k.gas <- LakeMetabolizer::k600.2.kGAS.base(k600, wtr, gas="O2")
  do.sat <- LakeMetabolizer::o2.at.sat.base(wtr, altitude=0, salinity=0,
                                            model="garcia-benson")
  ols_timeseries(datetime, x[["doobs_0.5"]], do.sat, k.gas,
                 rep(mix_depth_m, length(datetime)), x$par, wtr)
}
