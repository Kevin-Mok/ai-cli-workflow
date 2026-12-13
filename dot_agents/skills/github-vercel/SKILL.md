---
name: github-vercel
description: Use when publishing a local web app to GitHub and linking it to a Vercel project for automatic production deployments.
---

# Publish a GitHub-backed Vercel site

Confirm the intended GitHub owner, repository visibility, Vercel scope, project, production branch and public URL from the request and signed-in accounts. Check both destinations first. Reuse an existing target only when its ownership and contents match. Treat an existing unrelated repository, project or domain as a conflict.

1. Check Git status, history and remotes. Initialize a branch only for a new repository. Audit the files and reachable history that will become public, including prior commits, media, reference captures, .env files and provider metadata. Stage only reviewed source and build inputs. Keep local .vercel data and secrets out of both Git and upload sources.
2. Use the repo's existing install, build and test commands. Set Vercel's root, output, runtime and build settings to the actual app. For a client-side router, test a direct nested URL on the deployed site.
3. Use gh-axi repo create for the requested visibility, then configure origin and push the reviewed branch. Use vercel link for the selected scope/project and vercel git connect for the GitHub origin. Verify the recorded repository and production branch. If Vercel lacks GitHub App access, use the Git settings to grant access to the specific repository. CLI deployment alone does not establish automatic updates.
4. Push an intended commit to the production branch after linking. Check Vercel's deployment record for the same Git SHA and Ready status. Check the requested production URL over HTTPS and confirm it serves the app. For an existing initial commit, use a deployment from that Git ref or the next authorized, meaningful change. Report the repository URL, production URL, verified SHA and how later local commits become live. Uncommitted changes stay local.
