# Hosting Notes

## Netlify and this app
This project is a **Streamlit (Python server)** app. Netlify is designed for static frontends/serverless functions and does not host long-running Streamlit services directly.

## Recommended hosted option: Render (public URL)
1. Push this folder to a GitHub repo.
2. Create a free account on Render.
3. In Render, choose **New + -> Blueprint** and connect the repo.
4. Render will detect `render.yaml` and deploy automatically.
5. After deploy, open the generated URL and use it in Microsoft Teams.

### Included config
- `render.yaml` uses:
  - Build: `pip install -r requirements.txt`
  - Start: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

## Alternative hosted option: Streamlit Community Cloud
1. Push to GitHub.
2. On Streamlit Community Cloud, create a new app from the repo.
3. Set main file to `app.py`.
4. Deploy and share the app URL.
