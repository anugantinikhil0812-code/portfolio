# Portfolio (Next.js 15) with admin panel
npm install && npm run dev      -> http://localhost:3000  (admin: /admin, dev password "admin", saves to data/portfolio.json)

Production (Vercel): import the repo, then set the 5 variables from .env.example.
Admin edits are committed to data/portfolio.json via the GitHub API; the host redeploys automatically.
Without ADMIN_PASSWORD and SESSION_SECRET in production, login is refused.
Sections (including the optional "Ask my portfolio" terminal) are switched on and off under "sections" in the admin.
Photo and resume: /admin > profile. Photo is cropped square (public/photo.jpg); resume is a PDF up to 4 MB (public/resume.pdf). Then Save & publish.
Achievements: add them in /admin > achievements; they appear in the Background timeline once filled.
