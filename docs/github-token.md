# Set up GitHub access

Morfeo installs and works without a GitHub account: the package is on PyPI and the repositories it queries are public. The token is needed to **push changes** to the framework (`git push`), open pull requests or clone private repositories.

The examples use the account `amalvarezme` and the repository `LIAUNAL/propuestasmorfeo-ia`. Replace them with yours.

The [Connect GitHub](https://liaunal.github.io/propuestasmorfeo-ia/#github-1) chapter of the interactive guide shows the classic-token path step by step. This document also covers signing in from the browser and fine-grained tokens, which are limited to the repositories you choose.

## The short way: sign in from the browser

If you have [GitHub CLI](https://cli.github.com/), you do not need to create the token by hand:

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git        # git uses the same session
gh api user -q .login    # should answer: amalvarezme
```

For a server without a browser, or when you want to limit access to a single repository, generate a token.

## 1. Generate the token on GitHub

![Path on GitHub to generate the token and sample values for the form](assets/github-token.svg)

1. Sign in to GitHub and open **Settings** from your profile picture. Continue through **Developer settings**, **Personal access tokens**, **Fine-grained tokens** and **Generate new token**. The direct link is <https://github.com/settings/personal-access-tokens/new>. GitHub may ask you to confirm your identity.
2. Fill in the form:

   | Field | Sample value |
   |---|---|
   | Token name | `morfeo-amalvarezme` |
   | Expiration | 90 days |
   | Resource owner | `LIAUNAL`, the organization that owns the repository |
   | Repository access | Only select repositories: `LIAUNAL/propuestasmorfeo-ia` |
   | Permissions | Contents: Read and write. Pull requests: Read and write |

   Add **Workflows: Read and write** only if you are going to modify files in `.github/workflows/`.
3. Click **Generate token** and copy the value, which starts with `github_pat_`. GitHub does not show it again.

This [link with the form prefilled](https://github.com/settings/personal-access-tokens/new?name=morfeo&target_name=LIAUNAL&expires_in=90&contents=write&pull_requests=write) brings the name, owner, lifetime and permissions; you still have to choose the repository.

If the organization requires approval, the token stays pending until an administrator accepts it and, meanwhile, it only reads public resources.

**When to use a classic token.** Fine-grained tokens do not work if you collaborate on a repository without being a member of the organization. In that case go to **Tokens (classic)** and check `repo`, `workflow`, `read:org` and `gist`. That token reaches every repository your account can reach, so it is best to give it a short lifetime.

## 2. Use the token on your computer

With a fine-grained token, `read -rs` receives it without showing it on screen or saving it in the history:

```bash
read -rs GH_TOKEN && export GH_TOKEN    # paste the token and press Enter
gh auth setup-git
```

The variable lasts as long as that terminal. With a classic token, `gh` can save the session:

```bash
read -rs TOKEN                          # paste the token and press Enter
printf '%s' "$TOKEN" | gh auth login --with-token
unset TOKEN
gh auth setup-git
```

Without GitHub CLI, `git` asks for the credentials on the first `push`. In **Password** goes the token, not the account password:

```text
Username for 'https://github.com': amalvarezme
Password for 'https://amalvarezme@github.com': (paste the token; it is not shown as you type)
```

## 3. Check that it works

From the repository folder, on a branch of your own:

```bash
gh api user -q .login           # should answer: amalvarezme
git push --dry-run origin HEAD  # tests access without pushing anything
```

| Message | Likely cause |
|---|---|
| `Authentication failed` | The token expired, was copied incompletely or the account password was used |
| `403` or `Permission denied` | *Contents: Read and write* is missing, the repository is not selected or the organization has not approved the token |
| A different user answers | There is another active session; check `gh auth status` |

## 4. Take care of the token

- Treat it like a password: do not write it in project files, in the repository URL, in a chat or in a screenshot.
- If it leaks, delete it immediately at <https://github.com/settings/personal-access-tokens> (or at <https://github.com/settings/tokens>, if it is a classic one) and generate another.
- When it expires, generate a new one and repeat step 2.

Reference: [GitHub documentation on personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).
