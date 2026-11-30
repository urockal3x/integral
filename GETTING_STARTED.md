# Getting Started (No Git Experience Needed)

This guide takes you from zero to:

1. Getting a copy of this project onto your computer
2. Opening it in VS Code
3. Seeing the MeritFeed web page running
4. Making your own changes with Gemini, then sending them back to GitHub

It should take about 20–30 minutes the first time. After that, the daily routine is only a few clicks (see [Daily routine](#daily-routine)).

---

## A few words first

- **GitHub** is the website that stores the project online: https://github.com/urockal3x/integral
- **Git** is the program on your computer that downloads the project and sends your changes back up.
- **Cloning** means downloading your own copy of the project, linked to GitHub so you can sync it later.
- **A commit** is a saved snapshot of your changes, with a short note about what you did.
- **Pushing** uploads your commits to GitHub. **Pulling** downloads everyone else's.

---

## Step 1: Get a GitHub account and access

1. If you don't have one, sign up at https://github.com/signup (it's free).
2. Anyone can download this project. To **upload** changes, the repo owner has to add you as a collaborator. Send them your GitHub username. They'll add it under **Settings → Collaborators**, and you'll get an email invite to accept.
   - If you've already uploaded files to this repo on the GitHub website, you already have access.

## Step 2: Install Git

**Mac**
1. Open **Terminal**. Press `Cmd + Space`, type `Terminal`, and press Enter.
2. Type `git --version` and press Enter.
3. If it shows a version number, you're done. If a box pops up asking to install "command line developer tools", click **Install** and wait for it to finish.

**Windows**
1. Download Git from https://git-scm.com/download/win
2. Run the installer and click **Next** on every screen. The default settings are fine.

## Step 3: Install VS Code

1. Download VS Code from https://code.visualstudio.com and install it.
   - **Mac:** open the downloaded file, then drag **Visual Studio Code** into your **Applications** folder.
   - **Windows:** run the installer. When asked, tick **"Add to PATH"** and **"Open with Code"**.
2. Open VS Code.

## Step 4: Clone the project into your Documents folder

1. In VS Code, open the **Command Palette**: `Cmd + Shift + P` (Mac) or `Ctrl + Shift + P` (Windows).
2. Type **`Git: Clone`** and press Enter.
3. Paste this address and press Enter:
   ```
   https://github.com/urockal3x/integral.git
   ```
4. A folder picker opens. Choose your **Documents** folder and click **Select as Repository Destination**.
5. When VS Code asks **"Would you like to open the cloned repository?"**, click **Open**.
6. If it asks **"Do you trust the authors of the files in this folder?"**, click **Yes, I trust the authors**.

You now have the project at **Documents/integral**. The file list on the left side of VS Code shows everything in it.

> **Prefer typing commands?** Do the same thing from a terminal:
> ```bash
> cd ~/Documents
> git clone https://github.com/urockal3x/integral.git
> code integral
> ```

## Step 5: See it running

The app is a website that runs on your own computer while you work on it. You need **Node.js** once, then two commands.

### Install Node.js (one time)

1. Go to https://nodejs.org and download the **LTS** version.
2. Run the installer and click **Next** / **Continue** through it.
3. Restart VS Code.

### Start the app

1. In VS Code, open a terminal: **Terminal → New Terminal**.
2. The first time only, type this and press Enter. It downloads the app's building blocks and takes a minute:
   ```bash
   npm install
   ```
3. Start the app:
   ```bash
   npm run dev
   ```
4. Open http://localhost:3000 in your browser.

You'll see the Integral feed with **sample data**: All / Sports / Prediction Markets / Stocks / Fantasy tabs, posts ranked by each author's verified skill in that topic, and locked picks. When you save a change to a file, the page updates by itself. To stop the app, click in the terminal and press `Ctrl + C`.

### Run the tests

```bash
npm test
```

This checks that the ranking and scoring math still work. Run it after any change to `src/lib/`.

<details>
<summary><strong>The original MeritFeed demo page</strong></summary>

John's first interactive prototype is kept at `prototype/meritfeed-demo.html`. Right-click it, choose **Reveal in Finder** (Mac) or **Reveal in File Explorer** (Windows), and double-click it to open it in your browser. It's frozen for reference; new work goes in the app.

</details>

---

## Step 6: Use Gemini inside VS Code

Yes, you can use Gemini directly in VS Code. Google makes a free extension called **Gemini Code Assist**. If you sign in with the same Google account as your Gemini Pro subscription, you get higher usage limits.

### Install it

1. In VS Code, click the **Extensions** icon in the left sidebar (four little squares), or press `Cmd + Shift + X` (Mac) / `Ctrl + Shift + X` (Windows).
2. Search for **Gemini Code Assist**. Install the one published by **Google**.
3. A **Gemini** (sparkle) icon appears in the left sidebar. Click it and choose **Sign in with Google**.
4. Sign in with the Google account that has your Gemini Pro subscription.

### Use it

- **Chat:** click the Gemini icon and ask questions about the code, for example *"Explain what src/lib/ranking/pipeline.ts does"* or *"Where is the ranking score calculated?"*
- **Agent mode:** turn on the **Agent** toggle in the Gemini chat panel. In this mode Gemini can edit files for you. Describe what you want, and it proposes changes for you to accept or reject.
- **Inline suggestions:** as you type, Gemini suggests code in grey text. Press `Tab` to accept.

### Tips for good results

- **Be specific about which file.** Say *"In src/app/page.tsx, show the author's follower count next to their handle."*
- **Know where things live.** Pages are in `src/app/`. The ranking engine is in `src/lib/ranking/` and the skill math is in `src/lib/scoring/`; both have tests. The plans are in `docs/`. Point Gemini at `docs/` when you want it to follow our decisions.
- **Check before you keep.** Look at http://localhost:3000 and run `npm test` before you save a change to GitHub.
- **Go one change at a time.** Small requests work better than "rebuild everything".

> **Another option:** Google also offers **Gemini CLI**, which runs in the VS Code terminal and uses the same Google sign-in. The extension is easier to start with.

---

## Step 7: Save your work and send it to GitHub

Use VS Code's **Source Control** panel, the icon in the left sidebar that looks like a branching line. It shows a number when you have changes.

1. **Pull first.** Click the **⋯** menu at the top of the Source Control panel and choose **Pull**. This downloads anyone else's recent changes so you don't overwrite them.
2. **Review your changes.** Every file you or Gemini changed is listed. Click a file to see exactly what changed (red = removed, green = added).
3. **Write a short message** in the box at the top that describes what you did, for example `Add leaderboard tab`.
4. Click **Commit**. If VS Code asks *"There are no staged changes. Would you like to stage all your changes and commit them directly?"*, click **Yes**.
5. Click **Sync Changes** (or **Publish Branch**) to upload to GitHub.
6. The first time, VS Code asks you to **sign in to GitHub**. Click **Allow** and approve in your browser.

Refresh https://github.com/urockal3x/integral and you'll see your changes.

---

## Daily routine

1. Open VS Code. It reopens the project automatically, or use **File → Open Recent**.
2. In Source Control, click **⋯ → Pull**.
3. Make changes, by hand or with Gemini.
4. Check them in the browser and run `npm test`.
5. In Source Control, write a message, then **Commit**, then **Sync Changes**.

---

## If something goes wrong

| Problem | Fix |
|---|---|
| **"Permission denied"** or **403** when syncing | You haven't been added as a collaborator yet, or haven't accepted the email invite. See Step 1. |
| **"Updates were rejected"** when syncing | Someone else pushed first. Click **⋯ → Pull**, then **Sync Changes** again. |
| **"Merge conflict"** | You and someone else changed the same lines. VS Code highlights both versions. Pick **Accept Current**, **Accept Incoming**, or **Accept Both**, save, then commit. You can also ask Gemini to *"help me resolve this merge conflict"*. |
| **`git` not found** | Git isn't installed. Redo Step 2, then restart VS Code. |
| **`npm` not found** | Node.js isn't installed. Do "Install Node.js" in Step 5, then restart VS Code. |
| **The app shows an error after you pull** | Someone added a new building block. Run `npm install` again, then `npm run dev`. |
| **You broke something and want to undo it** | In Source Control, right-click the file and choose **Discard Changes**. This undoes everything since your last commit for that file. |

### Things to avoid

- Don't commit passwords, API keys, or files like `.env`.
- Don't commit the `node_modules` or `.next` folders (the project is already set up to ignore them).
- When in doubt, **Pull before you start** and **Commit often** in small pieces.
