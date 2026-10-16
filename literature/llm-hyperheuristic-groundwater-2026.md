# LLM-assisted hyper-heuristic groundwater prediction — watch item

**Citation:** Li, M., Luo, Q., Xiao, Z., et al. (2026). *Scientific Reports*, 16, 21379. DOI: 10.1038/s41598-026-52801-3. [Open-access article and code link](https://www.nature.com/articles/s41598-026-52801-3).

The method uses an LLM to evolve optimization operators and select neural-network combinations. It evaluated two groundwater datasets (one USGS series sampled every 30 minutes but reduced to 1,656 consecutive days, and another with 176 observations) plus a Beijing temperature series. It used a 70/30 split and one-step prediction from four previous values; the best model combination differed by dataset.

The authors acknowledge LLM API cost/latency, small-sample overfitting, limited explainability and dependence on one LLM. Data are available from the authors on request. **Do not implement this now:** it conflicts with the zero-budget and one-month constraints. The useful lesson is that complex optimization must be justified against a strong, reproducible baseline.
