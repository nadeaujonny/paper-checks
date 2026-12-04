# Re-run of the main and additional models in:
#   "Peak alpha frequency is linked to visual temporal attention in 6-month-olds",
#   Scientific Reports (2024), doi 10.1038/s41598-024-79129-0
# Follows the authors' Analyses_Script.R (OSF cx7hb). Usage: Rscript reproduce.R path/to/DB.xlsx
suppressPackageStartupMessages({library(readxl); library(lme4); library(lmerTest)})
args <- commandArgs(trailingOnly = TRUE)
DB <- read_excel(args[1])
DB$PAF <- as.numeric(DB$PAF)
DB$trial_number <- as.numeric(DB$trial_number)
DB$Condition <- as.factor(DB$Condition)
DB$SaccadicLatency <- log(as.numeric(DB$SaccadicLatency))
cat("rows:", nrow(DB), " infant IDs:", length(unique(DB$ID)), " conditions:", levels(DB$Condition), "\n")

model <- lmer(SaccadicLatency ~ PAF * Condition + (1 | ID), data = DB)
cat("\n== Main model ==\n"); print(anova(model))

model4 <- lmer(SaccadicLatency ~ Condition * trial_number * PAF + (1 | ID), data = DB)
cat("\n== Additional model (model4) ==\n"); print(anova(model4))
