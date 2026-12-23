# mourtallah.com

Unified personal site and blog for Serigne Mourtallah M'backe Faye, consolidating `www.mourtallah.com` and `mourtallah.bearblog.dev` into a single Astro static site deployed on GitHub Pages.

## Local Development

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # outputs static site to ./dist
npm run preview  # preview production build locally
npm run build:paper -- <slug>  # regenerate Tufte PDF + LinkedIn 4:5 PDF from src/content/blog/<slug>.md
```

## Writing New Content

Everything is plain Markdown in `src/content/`:

- **Blog posts**: `src/content/blog/my-post.md`
  ```markdown
  ---
  title: "My Post Title"
  date: 2026-12-21
  description: "One-line summary"
  tags: ["data", "infra"]
  ---

  Your Markdown here...
  ```
- **Daily study logs**: `src/content/daily-log/my-topic.md`
- **Book notes**: `src/content/library/book-title.md`
- **Static assets / PDFs**: put in `public/` (e.g. `public/images/...` or `public/projects/...`)

## Deploying to `www.mourtallah.com` (GitHub Pages)

1. Push this project to your `mourtallah/mourtallah.github.io` repository (or replace its contents on `main`/`master`).
2. In GitHub repo **Settings → Pages**, set **Build and deployment → Source** to **GitHub Actions**.
3. The workflow in `.github/workflows/deploy.yml` builds and publishes `./dist` automatically on every push. `public/CNAME` keeps `www.mourtallah.com` configured automatically.
4. *(Optional)* On `mourtallah.bearblog.dev`, update your homepage/nav or set a redirect notice pointing readers to `https://www.mourtallah.com/`.
