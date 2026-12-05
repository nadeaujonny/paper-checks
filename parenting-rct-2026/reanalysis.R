# Re-analysis of the stress group-by-time interaction in:
#   "Effectiveness of the coping and parental competence intervention on mental well-being in parents of
#    preschool children with special educational needs: A randomized controlled trial",
#   Scientific Reports (2026), doi 10.1038/s41598-026-40244-9
# Data: CPC_Early_dataset.xlsx from the authors' OSF project y5dnu (made public 2026-12-04).
# Usage: Rscript reanalysis.R path/to/CPC_Early_dataset.xlsx
#
# The paper analysed a 2 (group) x 3 (time) repeated-measures ANOVA on DASS stress after multiple imputation
# (5 imputed datasets), reporting the mean F across imputations and the median p (authors' clarification).
# Here: (1) that procedure, repeated over 20 seeds to show its Monte Carlo spread; (2) the same ANOVA pooled
# with the standard D2 rule (Li, Meng, Raghunathan & Rubin 1991) over 50 imputations; (3) a linear mixed model
# on the observed data only (valid under missing-at-random without imputation).
suppressPackageStartupMessages({library(readxl); library(mice); library(lme4); library(lmerTest)})
args <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_excel(args[1]))
cat("participants:", nrow(d), " intervention:", sum(d$group == 1), " control:", sum(d$group == 0), "\n")
cat("missing stress: T2", sum(is.na(d$DASS_Stress_T2)), " T3", sum(is.na(d$DASS_Stress_T3)), "\n")

outcomes <- c(paste0("DASS_", rep(c("Stress", "Anxiety", "Depression"), each = 3), "_T", 1:3), paste0("PSOC_Sum_T", 1:3))
imp_data <- d[, c("group", outcomes)]          # imputation model: group plus all outcomes at all time points

rm_anova_F <- function(w) {                     # 2 x 3 mixed ANOVA, group x time interaction
  long <- data.frame(ID = factor(rep(seq_len(nrow(w)), 3)), group = factor(rep(w$group, 3)),
                     time = factor(rep(1:3, each = nrow(w))),
                     stress = c(w$DASS_Stress_T1, w$DASS_Stress_T2, w$DASS_Stress_T3))
  s <- summary(aov(stress ~ group * time + Error(ID / time), data = long))
  tab <- s[["Error: ID:time"]][[1]]
  row <- grep("group:time", rownames(tab))
  c(F = tab[row, "F value"], df1 = tab[row, "Df"], df2 = tab["Residuals", "Df"], p = tab[row, "Pr(>F)"])
}

d2_pool <- function(Fs, k) {                    # D2 pooling of Wald/F statistics
  m <- length(Fs); dstat <- Fs * k
  r2 <- (1 + 1 / m) * var(sqrt(dstat))
  D2 <- (mean(dstat) / k - (m + 1) / (m - 1) * r2) / (1 + r2)
  v <- k^(-3 / m) * (m - 1) * (1 + 1 / r2)^2
  c(D2 = D2, df1 = k, df2 = v, p = pf(D2, k, v, lower.tail = FALSE))
}

cat("\nComplete cases only (n with all three stress scores):\n")
cc <- d[complete.cases(d[, paste0("DASS_Stress_T", 1:3)]), ]
print(round(rm_anova_F(cc), 4)); cat("n =", nrow(cc), "\n")

cat("\n(1) Authors' procedure: m = 5, mean F and median p, over 20 seeds\n")
runs <- t(sapply(1:20, function(seed) {
  imp <- mice(imp_data, m = 5, method = "pmm", seed = seed, printFlag = FALSE)
  r <- t(sapply(1:5, function(i) rm_anova_F(complete(imp, i))))
  c(meanF = mean(r[, "F"]), medianP = median(r[, "p"]), D2p = d2_pool(r[, "F"], 2)[["p"]])
}))
print(round(apply(runs, 2, quantile, probs = c(0, .25, .5, .75, 1)), 4))
cat("share of seeds with median p < .05:", mean(runs[, "medianP"] < .05),
    "| with D2 p < .05:", mean(runs[, "D2p"] < .05), "\n")

cat("\n(2) Standard pooling: m = 50, D2\n")
imp50 <- mice(imp_data, m = 50, method = "pmm", seed = 2026, printFlag = FALSE)
r50 <- t(sapply(1:50, function(i) rm_anova_F(complete(imp50, i))))
print(round(d2_pool(r50[, "F"], 2), 4))
cat("per-imputation F: mean", round(mean(r50[, "F"]), 3), " range", round(range(r50[, "F"]), 3), "\n")

cat("\n(3) Linear mixed model on observed data: stress ~ group * time + (1 | ID)\n")
long_obs <- data.frame(ID = factor(rep(d$ID, 3)), group = factor(rep(d$group, 3)), time = factor(rep(1:3, each = nrow(d))),
                       stress = c(d$DASS_Stress_T1, d$DASS_Stress_T2, d$DASS_Stress_T3))
print(anova(lmer(stress ~ group * time + (1 | ID), data = long_obs)))
