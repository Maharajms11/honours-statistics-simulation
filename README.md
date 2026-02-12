# Honours Statistics Simulation Lab

Interactive simulation app for classroom demos of key concepts from RM Honours notes.

## Included simulations
- Long-run frequency and convergence (coin toss / law of large numbers)
- Binomial and normal distribution explorer
- Central Limit Theorem (sampling distribution of the mean)
- Hypothesis testing (p-values, alpha, Type I/II error, power)
- Confidence intervals and repeated-sample coverage
- Parametric vs non-parametric robustness (Welch t-test vs Mann-Whitney)

## Run locally
1. Create/activate a Python environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start app:
   ```bash
   streamlit run app.py
   ```

## One-click launch (macOS)
Double-click:
`launch_simulation.command`

What it does:
- creates `.venv` if needed
- installs/updates required packages
- opens `http://localhost:8501`
- starts the Streamlit app

To stop the app:
- in the Terminal window opened by the launcher, press `Ctrl + C`

## Demo via Microsoft Teams
1. Start the app with `launch_simulation.command`.
2. Join your Teams meeting.
3. Use Share -> Window (or Screen) and select the browser tab/window showing `localhost:8501`.
4. Keep the Terminal window running during the demo.

## Hosted deployment
For a public URL (so you do not need local screen sharing), see:
`DEPLOYMENT.md`

## Teaching use
For class demos, change one input at a time (for example, only sample size or only alpha) so students can isolate cause-and-effect in the output.
