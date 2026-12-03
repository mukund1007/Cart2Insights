# Cart2Insights: End-to-End Olist E-Commerce Data Pipeline & Analytics

An end-to-end data analytics project analyzing **99,441 orders** and **96,096 unique customers** across the 9-table Brazilian Olist E-Commerce dataset (2016–2018). The pipeline covers data auditing, cleaning, MySQL relational modeling, feature engineering, exploratory data analysis, statistical hypothesis testing, and an interactive Streamlit dashboard.

---

## Key Business & Statistical Findings

* **Delivery Timeliness Drives Customer Satisfaction:** Across 95,801 delivered and reviewed orders, on-time/early deliveries ($n = 88,140$) average **4.29 / 5.0** stars (**82.78%** satisfied), whereas late deliveries ($n = 7,661$) drop to **2.57 / 5.0** stars (**34.56%** satisfied) — confirmed via Mann-Whitney U ($p < 0.0001$, rank-biserial $r = 0.554$) and Chi-Square ($\chi^2 = 9847.54$, Cramér's $V = 0.321$).
* **Transit Duration vs. Freight Cost:** Total delivery days show a stronger negative correlation with review scores (Spearman $\rho = -0.2351, p < 0.0001$) than the freight-to-price ratio ($\rho = -0.0310, p < 0.0001$).
* **Top Revenue Categories & Seasonality:** **Health & Beauty** leads product revenue (**R$ 1,258,681** across 8,836 orders), followed by **Watches & Gifts** (**R$ 1,205,006**) and **Bed Bath Table** (**R$ 1,036,989**). Order volume peaked during Black Friday in **November 2017** (7,289 delivered orders; **R$ 1,153,364** GMV).
* **Payment Behavior:** Credit cards account for **76,795** transactions (**R$ 12.54M** total value, average **3.5 installments**) and carry a significantly higher median order value (**R$ 108.99**) than Boleto (**R$ 93.84**), debit cards (**R$ 89.30**), or vouchers (**R$ 70.38**) (Kruskal-Wallis $H = 901.81, p < 0.0001$).
* **Customer Retention Opportunity:** **96.88%** of customers (93,099) are one-time buyers, while **3.12%** (2,997) return for repeat purchases with a higher median order value (**R$ 108.28** vs. **R$ 105.66**, Mann-Whitney $U, p = 0.0068$).


