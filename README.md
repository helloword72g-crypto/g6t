# GameVault Pro 🎮

## Structure (Super Simple — No Build Needed!)
```
gamevault/
├── app.py              ← Flask backend + API
├── requirements.txt
├── Procfile
├── railway.json
├── nixpacks.toml
├── static/
│   └── index.html      ← FULL frontend (all-in-one, no React build)
├── uploads/            ← Auto-created
│   ├── images/
│   └── videos/
└── data/               ← Auto-created
    ├── products.json
    └── settings.json
```

## 🚀 Deploy on Railway (3 steps)

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "GameVault Pro"
git remote add origin https://github.com/YOURNAME/gamevault.git
git push -u origin main
```

### Step 2: Deploy on Railway
1. Go to https://railway.app → New Project
2. Click "Deploy from GitHub repo"
3. Select your repo
4. Railway auto-detects Python → deploys automatically ✅

### Step 3: Done!
Your site is live at: `https://your-project.up.railway.app`

---

## 💻 Run Locally
```bash
pip install -r requirements.txt
python app.py
# Open http://localhost:5000
```

---

## 🔐 Admin Panel
- Click **G avatar** (top right) → password: `admin123`
- Or go to **Profile → Admin Panel**

### Admin Features:
- ✏️ Create / Edit / Delete any listing
- 📷 Upload multiple images per listing
- 🎥 Upload video proof (100MB) or Telegram link
- ⭐ Feature/Unfeature listings
- 🔄 Quick status: Active / Sold / Hidden / Pending
- ⚙️ Site settings (name, UPI, Telegram, etc.)

---

## ⚠️ Note on File Storage
Railway free tier has ephemeral storage — uploaded files reset on redeploy.
For permanent storage, add Railway Volume or use Cloudinary.
