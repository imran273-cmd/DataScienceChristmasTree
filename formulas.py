"""Real LaTeX statistical and machine-learning expressions.
Rows are ordered bottom-up. Sums over i cover all n observations."""
ROWS = [
    (7.75, [r"\bar{x}=\tfrac{1}{n}\sum\nolimits_i x_i", r"s^2=\tfrac{1}{n-1}\sum\nolimits_i(x_i-\bar{x})^2"]),
    (7.15, [r"\rho=\operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y)", r"z=(x-\mu)/\sigma"]),
    (6.55, [r"P(A\mid B)=P(B\mid A)P(A)/P(B)", r"H(X)=-\sum\nolimits_xp(x)\log_2p(x)"]),
    (5.95, [r"\hat y=\mathbf w^\top\mathbf x+b", r"\sigma(z)=1/(1+e^{-z})"]),
    (5.35, [r"\mathrm{MSE}=\sum\nolimits_i(y_i-\hat y_i)^2/n"]),
    (4.75, [r"\mathcal L=-\sum\nolimits_k y_k\log\hat p_k", r"F_1=2PR/(P+R)"]),
    (4.15, [r"\theta_{t+1}=\theta_t-\eta\nabla_\theta\mathcal L(\theta_t)"]),
    (3.45, [r"\mathrm{softmax}(z)_i=\frac{e^{z_i}}{\sum_j e^{z_j}}"]),
    (3.0, [r"P=\frac{TP}{TP+FP}", r"R=\frac{TP}{TP+FN}"]),
    (1.9, [r"R^2=1-\frac{SS_{\mathrm{res}}}{SS_{\mathrm{tot}}}"]),
]
TRUNK = [r"\mathbf X\in\mathbb R^{n\times d}", r"\mathbf y\in\mathbb R^n"]
TITLE = "Selamat Merayakan Natal"
TAGLINE = "Data brings us insights, but humanity brings us together"
TEAM = "Tim Data MKAP"
CROWN = r"\hat y=f_\theta(\mathbf{x})"
