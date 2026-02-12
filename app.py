import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Honours Statistics Simulation Lab", layout="wide")

st.title("Honours Statistics Simulation Lab")
st.caption(
    "Interactive demos aligned with your notes: probability, distributions, CLT, hypothesis testing, and confidence intervals."
)

rng = np.random.default_rng()


def reset_rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


with st.sidebar:
    st.header("Global controls")
    seed = st.number_input("Random seed", min_value=0, max_value=10_000_000, value=42, step=1)
    rng = reset_rng(int(seed))


# -----------------------------------------------------------------------------
# TAB 1: Long-run frequency intuition
# -----------------------------------------------------------------------------
def tab_long_run_frequency() -> None:
    st.subheader("1) Randomness and Long-Run Frequency")
    st.write(
        "A short sequence can look clumpy. As the number of trials grows, the observed proportion stabilises near the true probability."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        n_tosses = st.slider("Number of tosses", min_value=20, max_value=5000, value=300, step=10)
    with col2:
        p_heads = st.slider("True P(Heads)", min_value=0.05, max_value=0.95, value=0.50, step=0.01)
    with col3:
        show_path = st.checkbox("Show running proportion path", value=True)

    tosses = rng.binomial(1, p_heads, size=n_tosses)
    running_prop = np.cumsum(tosses) / np.arange(1, n_tosses + 1)

    summary_cols = st.columns(3)
    summary_cols[0].metric("Observed proportion of heads", f"{running_prop[-1]:.3f}")
    summary_cols[1].metric("Expected proportion", f"{p_heads:.3f}")
    summary_cols[2].metric("Absolute error", f"{abs(running_prop[-1] - p_heads):.3f}")

    if show_path:
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=np.arange(1, n_tosses + 1),
                y=running_prop,
                mode="lines",
                name="Running proportion",
            )
        )
        fig.add_hline(y=p_heads, line_dash="dash", annotation_text="True probability")
        fig.update_layout(
            xaxis_title="Trial number",
            yaxis_title="Running proportion of heads",
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

    st.write(
        "Teaching note: random variation is expected in the short run; convergence is a long-run property, not a per-sequence guarantee."
    )


# -----------------------------------------------------------------------------
# TAB 2: Distribution explorer (binomial and normal)
# -----------------------------------------------------------------------------
def tab_distributions() -> None:
    st.subheader("2) Distribution Explorer")
    dist_choice = st.radio("Choose a distribution", ["Binomial", "Normal"], horizontal=True)

    if dist_choice == "Binomial":
        col1, col2 = st.columns(2)
        with col1:
            n = st.slider("n (number of trials)", min_value=1, max_value=100, value=20)
        with col2:
            p = st.slider("p (success probability)", min_value=0.01, max_value=0.99, value=0.50, step=0.01)

        x = np.arange(0, n + 1)
        pmf = stats.binom.pmf(x, n, p)
        df = pd.DataFrame({"x": x, "Probability": pmf})

        fig = px.bar(df, x="x", y="Probability", title="Binomial PMF")
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), xaxis_title="Number of successes")
        st.plotly_chart(fig, use_container_width=True)

        mean = n * p
        var = n * p * (1 - p)
        st.write(f"Mean = np = **{mean:.3f}**, Variance = np(1-p) = **{var:.3f}**")

    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            mu = st.slider("Mean (mu)", min_value=-10.0, max_value=10.0, value=0.0, step=0.1)
        with col2:
            sigma = st.slider("SD (sigma)", min_value=0.2, max_value=5.0, value=1.0, step=0.1)
        with col3:
            z_band = st.selectbox("SD band", [1, 2, 3], index=1)

        x = np.linspace(mu - 4 * sigma, mu + 4 * sigma, 1000)
        y = stats.norm.pdf(x, loc=mu, scale=sigma)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", name="Normal density"))

        low = mu - z_band * sigma
        high = mu + z_band * sigma
        mask = (x >= low) & (x <= high)
        fig.add_trace(
            go.Scatter(
                x=x[mask],
                y=y[mask],
                fill="tozeroy",
                mode="lines",
                name=f"Within {z_band} SD",
            )
        )

        fig.update_layout(
            title="Normal distribution with SD band",
            xaxis_title="x",
            yaxis_title="Density",
            margin=dict(l=20, r=20, t=40, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)

        band_prob = stats.norm.cdf(high, mu, sigma) - stats.norm.cdf(low, mu, sigma)
        st.metric(f"Probability within +/-{z_band} SD", f"{band_prob * 100:.2f}%")


# -----------------------------------------------------------------------------
# TAB 3: Central Limit Theorem
# -----------------------------------------------------------------------------
def tab_clt() -> None:
    st.subheader("3) Sampling Distributions and the CLT")
    st.write(
        "Sample means become more normal and less variable as sample size increases, even when raw data are skewed."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        base_dist = st.selectbox("Population distribution", ["Exponential (right-skewed)", "Uniform", "Normal"])
    with col2:
        sample_size = st.slider("Sample size per draw (n)", min_value=2, max_value=200, value=20)
    with col3:
        reps = st.slider("Number of repeated samples", min_value=200, max_value=15000, value=3000, step=200)

    if base_dist == "Exponential (right-skewed)":
        population = rng.exponential(scale=1.0, size=20000)
    elif base_dist == "Uniform":
        population = rng.uniform(-1, 1, size=20000)
    else:
        population = rng.normal(0, 1, size=20000)

    sample_means = []
    for _ in range(reps):
        draw = rng.choice(population, size=sample_size, replace=True)
        sample_means.append(np.mean(draw))
    sample_means = np.array(sample_means)

    c1, c2 = st.columns(2)
    with c1:
        pop_df = pd.DataFrame({"value": population})
        fig_pop = px.histogram(pop_df, x="value", nbins=60, title="Population distribution", opacity=0.8)
        fig_pop.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_pop, use_container_width=True)

    with c2:
        mean_df = pd.DataFrame({"sample_mean": sample_means})
        fig_means = px.histogram(mean_df, x="sample_mean", nbins=60, title="Sampling distribution of the mean", opacity=0.85)
        fig_means.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_means, use_container_width=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("Population SD", f"{np.std(population, ddof=1):.3f}")
    m2.metric("SD of sample means (estimated SE)", f"{np.std(sample_means, ddof=1):.3f}")
    m3.metric("Theoretical SE approx", f"{(np.std(population, ddof=1) / np.sqrt(sample_size)):.3f}")


# -----------------------------------------------------------------------------
# TAB 4: Hypothesis testing, p-values, Type I/II and power
# -----------------------------------------------------------------------------
def tab_hypothesis() -> None:
    st.subheader("4) Hypothesis Testing and Error Trade-offs")
    st.write(
        "Simulate repeated studies for a one-sample z-test to see p-values, alpha, Type I error, Type II error, and power."
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        mu0 = st.slider("Null mean (mu0)", min_value=-5.0, max_value=5.0, value=0.0, step=0.1)
    with col2:
        true_mu = st.slider("True mean in population", min_value=-5.0, max_value=5.0, value=0.3, step=0.1)
    with col3:
        sigma = st.slider("Known sigma", min_value=0.2, max_value=5.0, value=1.0, step=0.1)
    with col4:
        n = st.slider("Sample size n", min_value=5, max_value=300, value=40)

    c5, c6, c7 = st.columns(3)
    with c5:
        alpha = st.select_slider("Significance level alpha", options=[0.10, 0.05, 0.01], value=0.05)
    with c6:
        tails = st.radio("Test type", ["Two-tailed", "Right-tailed", "Left-tailed"], horizontal=False)
    with c7:
        reps = st.slider("Number of studies", min_value=300, max_value=20000, value=5000, step=200)

    samples = rng.normal(loc=true_mu, scale=sigma, size=(reps, n))
    means = samples.mean(axis=1)
    z_scores = (means - mu0) / (sigma / np.sqrt(n))

    if tails == "Two-tailed":
        p_values = 2 * (1 - stats.norm.cdf(np.abs(z_scores)))
        reject = p_values < alpha
    elif tails == "Right-tailed":
        p_values = 1 - stats.norm.cdf(z_scores)
        reject = p_values < alpha
    else:
        p_values = stats.norm.cdf(z_scores)
        reject = p_values < alpha

    observed_reject_rate = reject.mean()

    # Theoretical references
    if tails == "Two-tailed":
        zcrit = stats.norm.ppf(1 - alpha / 2)
        delta = (true_mu - mu0) / (sigma / np.sqrt(n))
        beta = stats.norm.cdf(zcrit - delta) - stats.norm.cdf(-zcrit - delta)
        theoretical_power = 1 - beta
    elif tails == "Right-tailed":
        zcrit = stats.norm.ppf(1 - alpha)
        delta = (true_mu - mu0) / (sigma / np.sqrt(n))
        theoretical_power = 1 - stats.norm.cdf(zcrit - delta)
    else:
        zcrit = stats.norm.ppf(alpha)
        delta = (true_mu - mu0) / (sigma / np.sqrt(n))
        theoretical_power = stats.norm.cdf(zcrit - delta)

    is_null_true = np.isclose(true_mu, mu0)

    m1, m2, m3 = st.columns(3)
    if is_null_true:
        m1.metric("Estimated Type I error", f"{observed_reject_rate:.3f}")
        m2.metric("Target alpha", f"{alpha:.3f}")
        m3.metric("Difference", f"{(observed_reject_rate - alpha):+.3f}")
    else:
        m1.metric("Estimated power", f"{observed_reject_rate:.3f}")
        m2.metric("Theoretical power", f"{theoretical_power:.3f}")
        m3.metric("Estimated Type II error (beta)", f"{(1 - observed_reject_rate):.3f}")

    p_df = pd.DataFrame({"p_value": p_values})
    fig = px.histogram(p_df, x="p_value", nbins=60, title="Distribution of p-values across repeated studies")
    fig.add_vline(x=alpha, line_dash="dash", annotation_text=f"alpha = {alpha}")
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

    st.write(
        "Interpretation guide: when the null is true, the rejection rate should track alpha; when the null is false, that rejection rate is power."
    )


# -----------------------------------------------------------------------------
# TAB 5: Confidence intervals and long-run coverage
# -----------------------------------------------------------------------------
def tab_confidence_intervals() -> None:
    st.subheader("5) Confidence Intervals and Repeated Sampling")
    st.write(
        "A 95% CI method covers the true parameter about 95% of the time over repeated samples."
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        true_mu = st.slider("True population mean", min_value=-5.0, max_value=5.0, value=0.0, step=0.1, key="ci_mu")
    with col2:
        sigma = st.slider("Population SD", min_value=0.2, max_value=5.0, value=1.0, step=0.1, key="ci_sigma")
    with col3:
        n = st.slider("Sample size", min_value=5, max_value=300, value=30, key="ci_n")
    with col4:
        ci_level = st.select_slider("CI level", options=[0.90, 0.95, 0.99], value=0.95)

    reps = st.slider("Number of repeated samples", min_value=50, max_value=2000, value=250, step=50, key="ci_reps")

    z_star = stats.norm.ppf(1 - (1 - ci_level) / 2)
    draws = rng.normal(loc=true_mu, scale=sigma, size=(reps, n))
    means = draws.mean(axis=1)
    se = sigma / np.sqrt(n)

    lower = means - z_star * se
    upper = means + z_star * se
    covered = (lower <= true_mu) & (upper >= true_mu)

    coverage_rate = covered.mean()

    m1, m2, m3 = st.columns(3)
    m1.metric("Observed coverage", f"{coverage_rate:.3f}")
    m2.metric("Target coverage", f"{ci_level:.3f}")
    m3.metric("Miss rate", f"{(1 - coverage_rate):.3f}")

    # Plot first subset so chart stays readable
    max_lines = min(reps, 150)
    idx = np.arange(max_lines)
    line_colors = np.where(covered[:max_lines], "Covered", "Missed")

    fig = go.Figure()
    for i in idx:
        color = "rgba(34,139,34,0.65)" if covered[i] else "rgba(178,34,34,0.75)"
        fig.add_trace(
            go.Scatter(
                x=[lower[i], upper[i]],
                y=[i, i],
                mode="lines",
                line=dict(color=color, width=2),
                showlegend=False,
            )
        )

    fig.add_vline(x=true_mu, line_dash="dash", annotation_text="True mean")
    fig.update_layout(
        title=f"First {max_lines} confidence intervals (green = covers true mean)",
        xaxis_title="Mean value",
        yaxis_title="Sample index",
        margin=dict(l=20, r=20, t=40, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)


# -----------------------------------------------------------------------------
# TAB 6: Parametric vs non-parametric under non-normality
# -----------------------------------------------------------------------------
def tab_parametric_vs_nonparametric() -> None:
    st.subheader("6) Parametric vs Non-parametric: Robustness Demo")
    st.write(
        "Compare Welch's t-test and Mann-Whitney across repeated studies under normal, skewed, or outlier-heavy data."
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        scenario = st.selectbox("Data-generating scenario", ["Normal", "Right-skewed (lognormal)", "Outlier contamination"])
    with col2:
        n1 = st.slider("Group A sample size", min_value=8, max_value=200, value=30, key="rob_n1")
    with col3:
        n2 = st.slider("Group B sample size", min_value=8, max_value=200, value=30, key="rob_n2")
    with col4:
        mean_shift = st.slider("True mean shift (B - A)", min_value=0.0, max_value=1.5, value=0.0, step=0.1)

    col5, col6 = st.columns(2)
    with col5:
        alpha = st.select_slider("Alpha", options=[0.10, 0.05, 0.01], value=0.05, key="rob_alpha")
    with col6:
        reps = st.slider("Number of repeated studies", min_value=300, max_value=10000, value=3000, step=200, key="rob_reps")

    def sample_group(size: int, shift: float) -> np.ndarray:
        if scenario == "Normal":
            return rng.normal(loc=shift, scale=1.0, size=size)
        if scenario == "Right-skewed (lognormal)":
            # Centered near 0 before applying the shift.
            x = rng.lognormal(mean=0.0, sigma=0.7, size=size) - np.exp(0.0 + 0.7**2 / 2)
            return x + shift
        # Mostly normal observations with occasional extreme values.
        base = rng.normal(loc=shift, scale=1.0, size=size)
        contam = rng.binomial(1, 0.06, size=size).astype(bool)
        if contam.any():
            base[contam] += rng.normal(loc=0.0, scale=8.0, size=contam.sum())
        return base

    p_t = np.empty(reps)
    p_u = np.empty(reps)
    for i in range(reps):
        a = sample_group(n1, 0.0)
        b = sample_group(n2, mean_shift)
        p_t[i] = stats.ttest_ind(a, b, equal_var=False).pvalue
        p_u[i] = stats.mannwhitneyu(a, b, alternative="two-sided").pvalue

    reject_t = np.mean(p_t < alpha)
    reject_u = np.mean(p_u < alpha)

    m1, m2, m3 = st.columns(3)
    label = "Estimated Type I error" if np.isclose(mean_shift, 0.0) else "Estimated power"
    m1.metric(f"{label} (Welch t-test)", f"{reject_t:.3f}")
    m2.metric(f"{label} (Mann-Whitney)", f"{reject_u:.3f}")
    m3.metric("Difference (MW - t)", f"{(reject_u - reject_t):+.3f}")

    df = pd.DataFrame(
        {
            "p_value": np.concatenate([p_t, p_u]),
            "Method": np.repeat(["Welch t-test", "Mann-Whitney"], repeats=[reps, reps]),
        }
    )
    fig = px.histogram(
        df,
        x="p_value",
        color="Method",
        nbins=50,
        barmode="overlay",
        opacity=0.55,
        title="P-value distributions by method",
    )
    fig.add_vline(x=alpha, line_dash="dash", annotation_text=f"alpha = {alpha}")
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)


# App tabs

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "Long-run frequency",
        "Distributions",
        "CLT",
        "Hypothesis testing",
        "Confidence intervals",
        "Param vs non-param",
    ]
)

with tab1:
    tab_long_run_frequency()
with tab2:
    tab_distributions()
with tab3:
    tab_clt()
with tab4:
    tab_hypothesis()
with tab5:
    tab_confidence_intervals()
with tab6:
    tab_parametric_vs_nonparametric()

st.markdown("---")
st.caption(
    "Designed for class demonstrations: vary one parameter at a time and discuss what changed and why."
)
