# Secrets Management

Retrieval sources (examples; replace with your actual providers):
- GitHub PAT: GitHub Settings → Developer settings → Personal access tokens (classic or fine-grained)
- Pexels API key: https://www.pexels.com/api/new/
- OpenAI API key: https://platform.openai.com/account/api-keys
- Anthropic API key: https://console.anthropic.com/
- AWS credentials: via IAM user/role per your cloud security policy

Storage locations
- Local development: .env (checked in as .env.sample only); .env is gitignored
- Local per-app overrides: .env.local if needed (also gitignored)
- CI: GitHub Actions → Settings → Secrets and variables → Actions
- Deployment: use your platform’s secret manager (e.g., AWS SSM Parameter Store, Doppler, 1Password)

Naming convention
- Prefer clear names: PEXELS_API_KEY, OPENAI_API_KEY, APP_HEALTHCHECK_URL, SMOKE_AUTH_TOKEN

Local .env usage
- Copy .env.sample to .env and fill values. The codebase uses python-dotenv to load it.

GitHub Actions secrets (examples)
- gh secret set APP_HEALTHCHECK_URL --body "https://your.api/health"
- gh secret set SMOKE_AUTH_TOKEN --body ""
- gh secret set PEXELS_API_KEY --body "pexels-..."

Production
- Use managed secret stores with rotation/audit. Reference them in deployment manifests; never bake secrets into images.