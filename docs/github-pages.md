# Publish a page of your project

A proposal or a thesis can have a public page: one link that says what the project is about, where it stands and what it has published. [GitHub Pages](https://docs.github.com/en/pages) hosts it for free. This is optional, and Morfeo never publishes anything on its own.

The interactive guide shows the same steps on screen, in the chapter "Publish its page" of each path: [applied-AI project](https://liaunal.github.io/propuestasmorfeo-ia/#publicar-1) and [postgraduate thesis](https://liaunal.github.io/propuestasmorfeo-ia/?flow=thesis#tesis-publicar-1). The page of the thesis used as an example is [online](https://amalvarezme.github.io/pagina-tesis-desempleo/).

## Before you start

- **The page is public**, also when its repository is private. Read every file before you upload it.
- Use a folder **outside** the project. What is under `proposals/` stays on your computer, and the page only carries what you copy on purpose.
- Leave out the budget, the personal data, the evaluations or jurors' reports, the inputs, the data you may not share and the results that are not published yet.
- Check that the call, your partners or your programme allow you to disclose the project.
- You need `git` and `gh` [connected to your account](github-token.md). With a free account, the repository has to be public.

## 1. Prepare the files

Ask the agent for the page, for example:

> Write a public page of this proposal: problem, objectives and methodology. Save it in `~/Documents/my-project-page`. Leave out the budget, people, evaluations and inputs.

The home page has to be called `index.html` and sit at the top of that folder. Other HTML files can go beside it, such as the slides of `/propuesta-presentacion` (`redaccion/presentacion/presentacion.html`, a single file) or the graphs of `grafos/`. Open them all in the browser and read them.

## 2. Create the repository

```bash
cd ~/Documents/my-project-page
git init -b main
git add . && git commit -m "docs: project page"
gh repo create my-project-page --public --source . --push
```

## 3. Turn the page on

On GitHub, open the repository and go to **Settings**, **Pages**. Under **Build and deployment**:

1. **Source**: **Deploy from a branch**.
2. **Branch**: `main` and the folder `/ (root)`.
3. Press **Save**.

The same choice from the terminal, inside the folder:

```bash
gh api -X POST 'repos/{owner}/{repo}/pages' -f 'source[branch]=main' -f 'source[path]=/'
gh api 'repos/{owner}/{repo}/pages' --jq '.html_url, .status'
```

`gh` replaces `{owner}` and `{repo}` with those of the repository you are in. When the status is `built`, the page is online. It can take up to 10 minutes.

## 4. Share it and keep it up to date

Open the address in a private window, where you see what everyone else sees, and share the link. To update the page, change the files and run `git add . && git commit -m "docs: update the page" && git push`; the link stays the same.

To take it down, go to **Settings**, **Pages**, open the menu with the three dots beside "Your site is live at" and choose **Unpublish site**. The repository is still public: change its visibility or delete it if it should not be seen either.

## Sources

GitHub documentation: [publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [creating a site](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site), [unpublishing a site](https://docs.github.com/en/pages/getting-started-with-github-pages/unpublishing-a-github-pages-site), [REST API for Pages](https://docs.github.com/en/rest/pages/pages) and [`gh repo create`](https://cli.github.com/manual/gh_repo_create).
