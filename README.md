# PARAMETRIX AI — Render Free deployment

Industry-agnostic parameter discovery, validation, dependency mapping and recommendations using Gradio + LangGraph.

## Deploy on Render Free

1. Create a GitHub repository and upload the contents of this project ZIP (not the ZIP file itself) to the repository root.
2. Sign in at https://render.com and open the Dashboard.
3. Click **New +** → **Web Service**.
4. Choose **Build and deploy from a Git repository**, connect GitHub, and select your repository.
5. Configure:
   - Name: `parametrix-ai` (or any available name)
   - Language/Runtime: `Python 3`
   - Branch: `main`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
   - Instance Type: **Free**
6. Click **Create Web Service** and wait for the build/deploy to finish.
7. Open the `onrender.com` URL shown on the service page.

Render supplies the `PORT` environment variable. `app.py` listens on that port and binds to `0.0.0.0`.

## Notes
- Free Render web services sleep after 15 minutes without traffic and can take about a minute to wake.
- The free service has limited RAM (currently 512 MB), so this deterministic LangGraph prototype should be kept lightweight. Do not add a large local Transformer model without upgrading/choosing suitable compute.
- This prototype uses Python rules and LangGraph orchestration; it is not a trained LLM and does not call an external LLM API.
- The tool functions are MCP-ready local functions, not a separately deployed MCP server.
