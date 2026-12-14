# Shared Wallet, doc 3 of 5: every folder and file, line by line (part 11 of 14)

This is part 11 of doc 3. Doc 2 showed the whole project from above, with its folder tree; this doc goes **into** every folder and file, in the order the tree lists them, and explains every line. This part covers **the frontend, first part: the project files, the app's start, the API layer and the login state**.

**All the parts of doc 3:**

- [part 1 (`03 code walkthrough_1.md`): the backend's core: the app package and `core/`, sections 1–11](03%20code%20walkthrough_1.md)
- [part 2 (`03 code walkthrough_2.md`): the pure rules and the tables: `domain/` and `models/`, sections 12–27](03%20code%20walkthrough_2.md)
- [part 3 (`03 code walkthrough_3.md`): the shapes of the data on the wire: `schemas/`, sections 28–35](03%20code%20walkthrough_3.md)
- [part 4 (`03 code walkthrough_4.md`): the SQL queries: `repositories/`, sections 36–44](03%20code%20walkthrough_4.md)
- [part 5 (`03 code walkthrough_5.md`): the business rules, first half: `services/`, sections 45–50](03%20code%20walkthrough_5.md)
- [part 6 (`03 code walkthrough_6.md`): the business rules, second half (1 of 2): expenses, balances, budgets in `services/`, sections 51–53](03%20code%20walkthrough_6.md)
- [part 7 (`03 code walkthrough_7.md`): the business rules, second half (2 of 2): recurring, imports, history, reports in `services/`, sections 54–57](03%20code%20walkthrough_7.md)
- [part 8 (`03 code walkthrough_8.md`): the routes: `api/`, sections 58–69](03%20code%20walkthrough_8.md)
- [part 9 (`03 code walkthrough_9.md`): the project root, the backend's settings files and the database migration, sections 70–78](03%20code%20walkthrough_9.md)
- [part 10 (`03 code walkthrough_10.md`): the tests: `tests/`, sections 79–87](03%20code%20walkthrough_10.md)
- **part 11 (`03 code walkthrough_11.md`): the frontend, first part: the project files, the app's start, the API layer and the login state, sections 88–102** (this part)
- [part 12 (`03 code walkthrough_12.md`): the frontend, second part: shared components, hooks, helper functions and the first five screens, sections 103–115](03%20code%20walkthrough_12.md)
- [part 13 (`03 code walkthrough_13.md`): the frontend, third part: the expenses, balances, budgets and recurring-bills screens, sections 116–120](03%20code%20walkthrough_13.md)
- [part 14 (`03 code walkthrough_14.md`): the frontend, last part: the import, members, activity, notifications and profile screens, sections 121–125](03%20code%20walkthrough_14.md)

**How each file is explained:** a folder starts with a short list of what each of its files does. Then each file has its own numbered section with the same five parts as every doc in this series: *Simple version*, *Real-life example*, *Real-world use case*, *Technical deep dive* (the whole file with line numbers, then what each line does) and *Connecting back*. Under the code, **Who uses this file** lists the files that import it, found by reading the real `import` lines; doc 4 (button by button) and doc 5 (call chains by topic) link back to these sections for the line-level detail.

**Common questions about this doc, and where each one is answered:**

- What does each file in `frontend/` do, in one line? → [the `frontend/` file list](#folder-frontend-6-files)
- What does `index.html` in `frontend/` do, line by line? → [section 88](#88-frontendindexhtml-the-one-web-page-of-the-app)
- What does `package.json` in `frontend/` do, line by line? → [section 89](#89-frontendpackagejson-the-frontends-identity-card-its-libraries-and-its-four-commands)
- What does `package-lock.json` in `frontend/` do, line by line? → [section 90](#90-frontendpackage-lockjson-the-exact-list-of-every-library-installed-with-checksums-first-lines-only)
- What does `tsconfig.json` in `frontend/` do, line by line? → [section 91](#91-frontendtsconfigjson-the-type-checkers-rules)
- What does `vite.config.ts` in `frontend/` do, line by line? → [section 92](#92-frontendviteconfigts-the-dev-servers-settings)
- What does `.env.example` in `frontend/` do, line by line? → [section 93](#93-frontendenvexample-a-sample-of-the-one-setting-you-may-want-to-change)
- What does each file in `frontend/src/` do, in one line? → [the `frontend/src/` file list](#folder-frontendsrc-3-files)
- What does `main.tsx` in `frontend/src/` do, line by line? → [section 94](#94-frontendsrcmaintsx-where-the-frontend-starts)
- What does `App.tsx` in `frontend/src/` do, line by line? → [section 95](#95-frontendsrcapptsx-which-address-shows-which-screen)
- What does `styles.css` in `frontend/src/` do, line by line? → [section 96](#96-frontendsrcstylescss-the-one-stylesheet-for-the-whole-app)
- What does each file in `frontend/src/api/` do, in one line? → [the `frontend/src/api/` file list](#folder-frontendsrcapi-3-files)
- What does `client.ts` in `frontend/src/api/` do, line by line? → [section 97](#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function)
- What does `endpoints.ts` in `frontend/src/api/` do, line by line? → [section 98](#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint)
- What does `types.ts` in `frontend/src/api/` do, line by line? → [section 99](#99-frontendsrcapitypests-the-shapes-of-everything-the-backend-sends-and-accepts)
- What does each file in `frontend/src/auth/` do, in one line? → [the `frontend/src/auth/` file list](#folder-frontendsrcauth-3-files)
- What does `AuthContext.tsx` in `frontend/src/auth/` do, line by line? → [section 100](#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app)
- What does `BellContext.tsx` in `frontend/src/auth/` do, line by line? → [section 101](#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar)
- What does `RequireAuth.tsx` in `frontend/src/auth/` do, line by line? → [section 102](#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen)

---

## Folder: `frontend/` (6 files)

The frontend's project files: the one HTML page, the list of libraries and the exact versions installed, and the settings for the type checker and the dev server. (The `src/` folder is next.)

**The files in this folder, in the order they are explained:**

- [`index.html`](#88-frontendindexhtml-the-one-web-page-of-the-app) — the single HTML page; React draws every screen inside its empty `<div id="root">`.
- [`package.json`](#89-frontendpackagejson-the-frontends-identity-card-its-libraries-and-its-four-commands) — names the project, lists the libraries it needs and defines `npm run dev`, `build`, `typecheck` and `preview`.
- [`package-lock.json`](#90-frontendpackage-lockjson-the-exact-list-of-every-library-installed-with-checksums-first-lines-only) — an automatically written file that records the exact version, download address and checksum of all 74 installed libraries.
- [`tsconfig.json`](#91-frontendtsconfigjson-the-type-checkers-rules) — tells TypeScript which language level to use, how strict to be, and which files to check.
- [`vite.config.ts`](#92-frontendviteconfigts-the-dev-servers-settings) — registers the React plugin and pins the dev server to port 5173.
- [`.env.example`](#93-frontendenvexample-a-sample-of-the-one-setting-you-may-want-to-change) — shows how to point the frontend at a backend on a different address.

## 88. `frontend/index.html`: the one web page of the app

### Simple version

A "single-page app" has **one** real HTML page. Every screen you see (the wallets list, the expenses table, the login box) is drawn into this page by JavaScript, so the browser never loads another page. This file is that one page: an empty box named `root` and a script tag that starts the app.

### Real-life example

An empty picture frame hanging on the wall. The frame never changes; the picture inside it is swapped by JavaScript whenever you click something.

### Real-world use case

Every Vite or React project starts with this file. It is also the only place for things that belong to the page as a whole, like the tab title (`Shared Wallet`) and the viewport tag that makes the page fit a phone screen.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  <!doctype html>
 2  <html lang="en">
 3    <head>
 4      <meta charset="UTF-8" />
 5      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
 6      <title>Shared Wallet</title>
 7    </head>
 8    <body>
 9      <!-- react draws the whole app inside this one div (react doc 07 section 4) -->
10      <div id="root"></div>
11      <script type="module" src="/src/main.tsx"></script>
12    </body>
13  </html>
```

**What each line does:**

- Line 1 — `<!doctype html>` tells the browser this is a modern HTML page.
- Line 2 — `<html lang="en">`: the page is in English (screen readers and translators use this).
- Line 3 — the head, which holds information **about** the page.
- Line 4 — `charset="UTF-8"` so every letter, including `₹` and `…`, shows correctly.
- Line 5 — the viewport tag: on a phone, use the real screen width instead of pretending to be a wide desktop.
- Line 6 — the title in the browser tab.
- Line 7 — closes the head.
- Line 8 — the body, the part of the page you see.
- Line 9 — a comment: React draws the whole app inside the next line.
- Line 10 — `<div id="root"></div>`, the empty frame. `main.tsx` finds it by the id `root`.
- Line 11 — `<script type="module" src="/src/main.tsx">` loads the app's first file. `type="module"` lets that file use `import`. The browser asks the dev server for `/src/main.tsx`, and Vite turns the TypeScript and JSX into plain JavaScript on the way.
- Lines 12–13 — closes the body and the html.

**Who uses this file:** nothing imports it; it is started or read directly (the browser requests it first, at `http://localhost:5173/`, and the Vite dev server answers with it).

### Connecting back

[react doc 07 section 4](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#4-how-the-app-starts) shows how the app starts, and [`frontend/src/main.tsx`](03%20code%20walkthrough_11.md#94-frontendsrcmaintsx-where-the-frontend-starts) is the file named on line 11. Doc 4 follows the start-up from the command `npm run dev` to the first screen.

---

## 89. `frontend/package.json`: the frontend's identity card: its libraries and its four commands

### Simple version

`package.json` is the project's **ID card and shopping list**. It says what the project is called, which libraries (other people's code) it needs and which exact versions, and it defines short commands. When you run `npm install`, npm reads this file and downloads everything on the list.

### Real-life example

A recipe card: the name of the dish, the ingredients with exact quantities, and the steps ("bake", "check the temperature").

### Real-world use case

Without this file nobody else could run your project: they would not know which libraries to install. With it, `npm install` rebuilds the same project on any computer.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  {
 2    "name": "shared-wallet-frontend",
 3    "private": true,
 4    "version": "1.0.0",
 5    "type": "module",
 6    "scripts": {
 7      "dev": "vite",
 8      "build": "tsc --noEmit && vite build",
 9      "typecheck": "tsc --noEmit",
10      "preview": "vite preview"
11    },
12    "dependencies": {
13      "react": "19.3.1",
14      "react-dom": "19.3.1",
15      "react-router-dom": "7.18.7"
16    },
17    "devDependencies": {
18      "@types/react": "19.3.3",
19      "@types/react-dom": "19.3.0",
20      "@vitejs/plugin-react": "6.3.1",
21      "typescript": "7.0.2",
22      "vite": "8.4.2"
23    }
24  }
```

**What each line does:**

- Line 1 — the opening brace; the whole file is one JSON object.
- Line 2 — `name`, the project's name.
- Line 3 — `private: true`: this project is not meant to be published to the npm registry. It also stops an accidental `npm publish`.
- Line 4 — `version`, the project's own version number.
- Line 5 — `"type": "module"`: `.js` files in this project use the modern `import`/`export` style.
- Line 6 — `scripts`, the short commands.
- Line 7 — `npm run dev` starts **Vite**, the development server. It serves the app on port 5173 (set in `vite.config.ts`) and refreshes the page when you save a file.
- Line 8 — `npm run build`: first `tsc --noEmit` (check every type, write nothing), and **only if that passes** (`&&`) `vite build`, which makes the production files in the `dist` folder.
- Line 9 — `npm run typecheck`: only the type check, without building.
- Line 10 — `npm run preview` serves the built `dist` folder, to try the production version locally.
- Line 11 — closes `scripts`.
- Line 12 — `dependencies`, the libraries the app needs **while running** in the browser.
- Line 13 — `react`, the library that draws screens from components.
- Line 14 — `react-dom`, which connects React to the browser's page.
- Line 15 — `react-router-dom`, the library that chooses which screen to show for each address. The versions have no `^` in front, so they are **exact**: nobody gets a newer version by surprise.
- Line 16 — closes `dependencies`.
- Line 17 — `devDependencies`, the tools needed only **while building**: they do not run in the browser.
- Lines 18–19 — `@types/react` and `@types/react-dom`, the TypeScript type descriptions of the two libraries.
- Line 20 — `@vitejs/plugin-react`, the Vite plugin that understands JSX and refreshes components in place.
- Line 21 — `typescript`, the compiler that checks the types.
- Line 22 — `vite`, the dev server and the build tool.
- Lines 23–24 — closes `devDependencies` and the object.

**Who uses this file:** nothing imports it; it is started or read directly (npm reads it when you run any `npm` command inside the `frontend` folder).

### Connecting back

[react doc 07 section 1](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#1-npm-and-packagejson) explained npm and `package.json` from zero. The exact installed versions are recorded in `package-lock.json` (next section).

---

## 90. `frontend/package-lock.json`: the exact list of every library installed, with checksums (first lines only)

### Simple version

`package.json` lists the 8 libraries **you** chose. Those libraries need other libraries, and those need others. `package-lock.json` is the full list of **all 74**, each with its exact version, where it was downloaded from and a checksum. Nobody edits it by hand: npm writes it.

### Real-life example

A shopping receipt. The recipe card says "flour", but the receipt says exactly which bag, from which shop, and has a stamp so you know it was not swapped.

### Real-world use case

With the lock file, `npm ci` installs **exactly** the same 74 libraries on every computer, and the checksums (`integrity`) make npm refuse a file that was tampered with. This is why the lock file must be committed to git.

### Technical deep dive

**The code** (lines 1 to 32 of the file's 1,364 lines, with line numbers; the other 1,332 lines repeat the entry on lines 23 to 32 once for each of the other 73 libraries):

```text
   1  {
   2    "name": "shared-wallet-frontend",
   3    "version": "1.0.0",
   4    "lockfileVersion": 3,
   5    "requires": true,
   6    "packages": {
   7      "": {
   8        "name": "shared-wallet-frontend",
   9        "version": "1.0.0",
  10        "dependencies": {
  11          "react": "19.3.1",
  12          "react-dom": "19.3.1",
  13          "react-router-dom": "7.18.7"
  14        },
  15        "devDependencies": {
  16          "@types/react": "19.3.3",
  17          "@types/react-dom": "19.3.0",
  18          "@vitejs/plugin-react": "6.3.1",
  19          "typescript": "7.0.2",
  20          "vite": "8.4.2"
  21        }
  22      },
  23      "node_modules/@oxc-project/types": {
  24        "version": "0.161.0",
  25        "resolved": "https://registry.npmjs.org/@oxc-project/types/-/types-0.161.0.tgz",
  26        "integrity": "sha512-9vJdwWhmlmA/bqykS4fdREI7aDvCjoYucXAB8ARsIZWFLx/1NeNXhTPgQab6ZuDp99exJXBlY1mY/oJf7rXYqg==",
  27        "dev": true,
  28        "license": "MIT",
  29        "funding": {
  30          "url": "https://github.com/sponsors/oxc-project"
  31        }
  32      },
```

**What each line does:**

- Line 1 — the opening brace; the file is JSON.
- Lines 2–3 — the project's own name and version, copied from `package.json`.
- Line 4 — `lockfileVersion: 3`: the format of this file (the current npm format).
- Line 5 — `requires: true`: libraries can depend on other libraries.
- Line 6 — `packages`: the list of everything installed. Every key below is a **folder path**.
- Line 7 — the key `""` (empty) stands for **this project itself**.
- Lines 8–9 — its name and version again.
- Lines 10–14 — its `dependencies`, a copy of the three run-time libraries from `package.json`.
- Lines 15–21 — its `devDependencies`, a copy of the five build tools.
- Line 22 — closes the project's own entry.
- Line 23 — the first library, `node_modules/@oxc-project/types`: the key is the folder where npm puts it. (`@oxc-project` is a publisher's name, called a scope.) It is an indirect library: it was not chosen by us, but a tool we chose needs it.
- Line 24 — its exact version, `0.161.0`.
- Line 25 — `resolved`: the exact download address.
- Line 26 — `integrity`: a checksum (a fingerprint of the file's contents). If the downloaded file has a different fingerprint, npm refuses to install it.
- Line 27 — `"dev": true`: only needed for building.
- Line 28 — its licence, `MIT`, a permissive open-source licence.
- Lines 29–31 — `funding`: where to donate to the authors (npm shows this after an install).
- Line 32 — closes the entry. The next 73 entries have the same shape; some add `cpu`, `os` and `engines` lines, like the second library.

**Who uses this file:** nothing imports it; it is started or read directly (npm reads and writes it; `npm install` updates it and `npm ci` installs exactly what it lists).

### Connecting back

[react doc 07 section 1](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#1-npm-and-packagejson) explained the lock file. Of the 74 libraries, 65 are used only for building (`"dev": true`) and 49 are **optional**, one per computer type (for example one build of the tool for Windows and others for Linux and Android); npm installs only the one that fits your machine.

---

## 91. `frontend/tsconfig.json`: the type checker's rules

### Simple version

TypeScript checks your code for mistakes **before** it runs, for example passing a number where text is expected. `tsconfig.json` is its rulebook: how strict to be, which kinds of code are allowed, and which folders to look at. It does not build the app (Vite does that); it only checks.

### Real-life example

A proofreader's checklist. It does not write the book; it only marks the mistakes, and this checklist says "be strict, flag every unused word, check only the chapters in these folders".

### Real-world use case

Strict type checking catches a whole class of bugs (a missing field, a wrong id type) while you type, instead of when a user hits them. `npm run build` stops if the check fails.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  {
 2    "compilerOptions": {
 3      "target": "ES2022",
 4      "lib": ["ES2022", "DOM", "DOM.Iterable"],
 5      "module": "ESNext",
 6      "moduleResolution": "bundler",
 7      "jsx": "react-jsx",
 8      "types": ["vite/client"],
 9      "strict": true,
10      "noUnusedLocals": true,
11      "noUnusedParameters": true,
12      "noFallthroughCasesInSwitch": true,
13      "verbatimModuleSyntax": true,
14      "skipLibCheck": true,
15      "noEmit": true
16    },
17    "include": ["src", "vite.config.ts"]
18  }
```

**What each line does:**

- Lines 1–2 — the object and `compilerOptions`, the settings.
- Line 3 — `target: ES2022`: the JavaScript version the checker assumes (modern browsers all run it).
- Line 4 — `lib`: which built-in things exist: `ES2022` (the language), `DOM` (the browser's page, `document`, `fetch`, `localStorage`) and `DOM.Iterable` (loops over browser lists).
- Line 5 — `module: ESNext`: the code uses `import` and `export`.
- Line 6 — `moduleResolution: bundler`: imports are resolved the way a bundler such as Vite does it (you can write `from "./App"` with no file ending).
- Line 7 — `jsx: react-jsx`: the JSX tags are checked and turned into React calls automatically, so a file does not need `import React`.
- Line 8 — `types: ["vite/client"]` adds Vite's own names, such as `import.meta.env`.
- Line 9 — `strict: true` switches on the whole strict family (no hidden `any`, no missing `null` checks). It is the most important line.
- Lines 10–11 — `noUnusedLocals` and `noUnusedParameters` turn a forgotten variable or parameter into an error.
- Line 12 — `noFallthroughCasesInSwitch`: a `case` in a `switch` must not run into the next by accident.
- Line 13 — `verbatimModuleSyntax`: an import that is only a type must be written `import type`. This is why the code has lines like `import type { User } from "../api/types"`.
- Line 14 — `skipLibCheck`: do not re-check the libraries' own type files, which saves time.
- Line 15 — `noEmit`: write no JavaScript files; Vite does the building.
- Lines 16–17 — closes the options; `include` names the two things to check: the `src` folder and `vite.config.ts`.
- Line 18 — closes the object.

**Who uses this file:** nothing imports it; it is started or read directly (`tsc` (run by `npm run build` and `npm run typecheck`) and your editor read it by itself).

### Connecting back

[react doc 07 section 3](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#3-tsconfig-and-the-type-checker) explained each of these options. [`frontend/src/api/types.ts`](03%20code%20walkthrough_11.md#99-frontendsrcapitypests-the-shapes-of-everything-the-backend-sends-and-accepts) is where the backend's shapes are written down for this checker.

---

## 92. `frontend/vite.config.ts`: the dev server's settings

### Simple version

Vite is the program that serves the app while you develop and builds it for production. This small file tells Vite two things: "use the React plugin", and "always run on port 5173, and if that port is busy, stop with an error".

### Real-life example

A shop's opening instructions: which door to unlock, and "always open the front door on the same street".

### Real-world use case

The backend's CORS setting allows exactly one browser address, `http://localhost:5173`. If Vite quietly moved to port 5174, every request to the backend would be blocked by the browser. `strictPort` turns that silent problem into a loud error.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  import react from "@vitejs/plugin-react";
2  import { defineConfig } from "vite";
3  
4  // the dev server must be on port 5173, the only address the backend's cors setting allows;
5  // strictPort makes vite stop with an error instead of quietly moving to 5174 (react doc 07 section 2)
6  export default defineConfig({
7    plugins: [react()],
8    server: { port: 5173, strictPort: true },
9  });
```

**What each line does:**

- Line 1 — the React plugin, which lets Vite understand JSX and refresh a component in place when you save.
- Line 2 — `defineConfig`, a helper that gives the editor hints about what the settings can be.
- Lines 4–5 — a comment with the reason: the port must be 5173, the only address the backend allows, and `strictPort` makes Vite stop with an error instead of moving to 5174.
- Line 6 — `export default defineConfig({`: Vite reads the default export as its settings.
- Line 7 — `plugins: [react()]` switches the React plugin on.
- Line 8 — `server: { port: 5173, strictPort: true }`: the dev server's address.
- Line 9 — closes the settings.

**Who uses this file:** nothing imports it; it is started or read directly (Vite reads it when you run `npm run dev`).

### Connecting back

[react doc 07 section 2](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#2-vite) explained Vite, and [react doc 06 section 4](../../react/docs/06%20talking%20to%20the%20backend.md#4-cors-from-the-browser-side) explained CORS from the browser's side. The backend's side is in [`backend/app/main.py`](03%20code%20walkthrough_1.md#4-backendappmainpy-building-the-app) and [`backend/app/config.py`](03%20code%20walkthrough_1.md#2-backendappconfigpy-the-settings).

---

## 93. `frontend/.env.example`: a sample of the one setting you may want to change

### Simple version

A `.env` file holds settings that differ between computers. This `.env.example` is a **safe sample** that is saved in git: copy it to `.env` and edit the address if your backend runs somewhere else. It holds no secret, only an address.

### Real-life example

A form with the answers pre-filled: you only change the line that is different for you.

### Real-world use case

In a real deployment the frontend and the backend are on different addresses. Reading the address from a setting means the same code works on your laptop and on a server.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
1  # copy to .env to point the frontend at a different backend (react doc 07 section 5)
2  VITE_API_URL=http://localhost:8000
```

**What each line does:**

- Line 1 — a comment: copy this file to `.env` to change the backend's address.
- Line 2 — `VITE_API_URL=http://localhost:8000`: the backend's address. The `VITE_` prefix is required: Vite hides every other name from the browser on purpose, so a secret cannot leak by accident.

**Who uses this file:** nothing imports it; it is started or read directly (Vite reads a real `.env` file (not this sample) when it starts).

### Connecting back

[react doc 07 section 5](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#5-environment-variables) explained environment variables in Vite: only names starting with `VITE_` reach the browser code. The line that reads this setting is line 4 of [`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function). The project's `.gitignore` (part 9) keeps a real `.env` out of git.

---

## Folder: `frontend/src/` (3 files)

The frontend's own code, top level: the file where the app starts, the map of routes, and the stylesheet. Everything else lives in sub-folders.

**The files in this folder, in the order they are explained:**

- [`main.tsx`](#94-frontendsrcmaintsx-where-the-frontend-starts) — finds the `root` box and draws the app into it, wrapped in the router and the login state.
- [`App.tsx`](#95-frontendsrcapptsx-which-address-shows-which-screen) — the table of routes: login and register, then every screen that needs a logged-in user, inside the shared frames.
- [`styles.css`](#96-frontendsrcstylescss-the-one-stylesheet-for-the-whole-app) — the colours, the spacing and the look of every class name that the screens use.

## 94. `frontend/src/main.tsx`: where the frontend starts

### Simple version

This is the first file of the app's own code. It does three things: find the empty `<div id="root">`, draw the app inside it, and wrap the app in two helpers, one that reads the address bar (the router) and one that remembers who is logged in (the auth provider).

### Real-life example

The first scene of a play: the stage manager opens the curtain (`createRoot`), and the actors come on already wearing the two things every scene needs, a map of the theatre (the router) and a name badge (the login state).

### Real-world use case

Every React app has a file like this. The order of the wrappers matters: anything inside a wrapper can use what the wrapper provides, so the screens can read both the current address and the logged-in user.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { StrictMode } from "react";
 2  import { createRoot } from "react-dom/client";
 3  import { BrowserRouter } from "react-router-dom";
 4  
 5  import { App } from "./App";
 6  import { AuthProvider } from "./auth/AuthContext";
 7  import "./styles.css";
 8  
 9  // the frontend starts here: find <div id="root"> in index.html and draw the app inside it (react doc 07 section 4)
10  createRoot(document.getElementById("root")!).render(
11    <StrictMode>
12      {/* the router reads the browser's address bar (react doc 04 section 1) */}
13      <BrowserRouter>
14        <AuthProvider>
15          <App />
16        </AuthProvider>
17      </BrowserRouter>
18    </StrictMode>,
19  );
```

**What each line does:**

- Line 1 — `StrictMode`, a wrapper that makes React run extra checks while you develop.
- Line 2 — `createRoot`, which connects React to a real element in the page.
- Line 3 — `BrowserRouter`, the router that uses the browser's address bar.
- Line 5 — `App`, the component that holds all the routes.
- Line 6 — `AuthProvider`, the component that remembers who is logged in.
- Line 7 — `import "./styles.css"`: an import with no name. It runs the stylesheet file, and Vite adds the CSS to the page.
- Line 9 — a comment: the frontend starts here.
- Line 10 — `document.getElementById("root")!` finds the empty div from `index.html`. The `!` tells TypeScript "I promise it exists". `createRoot(...).render(` then draws what follows inside it.
- Line 11 — `<StrictMode>`: in development, React runs each component and each effect twice to expose hidden bugs. It does nothing in the production build.
- Line 12 — a comment inside the JSX (comments in JSX are written `{/* ... */}`): the router reads the address bar.
- Line 13 — `<BrowserRouter>`: from here down, components can ask "what is the address?".
- Line 14 — `<AuthProvider>`: from here down, components can ask "who is logged in?". It sits **inside** the router so that, if needed, it could use the router too.
- Line 15 — `<App />`: the whole application.
- Lines 16–18 — the closing tags, innermost first, and the `,` that ends the `.render(...)` call.
- Line 19 — closes the call: `);`.

**Who uses this file:** nothing imports it; it is started or read directly (the script tag on line 11 of `index.html` loads it).

### Connecting back

[react doc 07 section 4](../../react/docs/07%20vite%2C%20npm%20and%20the%20project%20files.md#4-how-the-app-starts) explained how the app starts, [react doc 04 section 1](../../react/docs/04%20routing.md#1-what-a-router-is) explained the router and [react doc 05 section 3](../../react/docs/05%20context%20and%20custom%20hooks.md#3-a-provider-component) the provider. The next section ([`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen)) is what gets drawn inside. Doc 4 follows the start-up in order.

---

## 95. `frontend/src/App.tsx`: which address shows which screen

### Simple version

This file is the **map**. For every address in the browser's address bar it says which screen (component) to draw. Some routes sit **inside** others: the inner route is drawn inside the outer one's frame, so the top bar stays while only the middle changes.

### Real-life example

A building's signboard in the lobby: "Floor 1: reception, Floor 2: wallets, and inside the Wallet suite: expenses, balances, budgets...". Visitors without a pass are stopped at the lobby desk before any floor.

### Real-world use case

Every multi-screen app has a routes file. This one also protects the screens: everything inside `RequireAuth` is only for logged-in users, and an unknown address goes to the home page instead of showing a blank screen.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { Navigate, Route, Routes } from "react-router-dom";
 2  
 3  import { RequireAuth } from "./auth/RequireAuth";
 4  import { AppLayout } from "./components/AppLayout";
 5  import { ActivityPage } from "./pages/ActivityPage";
 6  import { BalancesPage } from "./pages/BalancesPage";
 7  import { BudgetsPage } from "./pages/BudgetsPage";
 8  import { DashboardPage } from "./pages/DashboardPage";
 9  import { ExpenseFormPage } from "./pages/ExpenseFormPage";
10  import { ExpensesPage } from "./pages/ExpensesPage";
11  import { ImportPage } from "./pages/ImportPage";
12  import { LoginPage } from "./pages/LoginPage";
13  import { MembersPage } from "./pages/MembersPage";
14  import { NotificationsPage } from "./pages/NotificationsPage";
15  import { ProfilePage } from "./pages/ProfilePage";
16  import { RecurringPage } from "./pages/RecurringPage";
17  import { RegisterPage } from "./pages/RegisterPage";
18  import { WalletLayout } from "./pages/WalletLayout";
19  import { WalletsPage } from "./pages/WalletsPage";
20  
21  // which url shows which screen; routes inside routes share the outer one's frame (react doc 04 sections 2 and 3)
22  export function App() {
23    return (
24      <Routes>
25        <Route path="/login" element={<LoginPage />} />
26        <Route path="/register" element={<RegisterPage />} />
27        {/* everything below needs a logged-in user */}
28        <Route element={<RequireAuth />}>
29          <Route element={<AppLayout />}>
30            <Route path="/" element={<WalletsPage />} />
31            <Route path="/notifications" element={<NotificationsPage />} />
32            <Route path="/profile" element={<ProfilePage />} />
33            <Route path="/wallets/:walletId" element={<WalletLayout />}>
34              <Route index element={<DashboardPage />} />
35              <Route path="expenses" element={<ExpensesPage />} />
36              <Route path="expenses/new" element={<ExpenseFormPage />} />
37              <Route path="expenses/:expenseId" element={<ExpenseFormPage />} />
38              <Route path="balances" element={<BalancesPage />} />
39              <Route path="budgets" element={<BudgetsPage />} />
40              <Route path="recurring" element={<RecurringPage />} />
41              <Route path="import" element={<ImportPage />} />
42              <Route path="members" element={<MembersPage />} />
43              <Route path="activity" element={<ActivityPage />} />
44            </Route>
45          </Route>
46        </Route>
47        <Route path="*" element={<Navigate to="/" replace />} />
48      </Routes>
49    );
50  }
```

**What each line does:**

- Line 1 — the three router tools used below: `Navigate` (a redirect), `Route` and `Routes`.
- Line 3 — `RequireAuth`, the guard.
- Line 4 — `AppLayout`, the top bar frame.
- Lines 5–19 — the 14 screens and `WalletLayout` (the frame of a single wallet), one import each, in alphabetical order.
- Line 21 — a comment: which address shows which screen, and a route inside a route shares the outer one's frame.
- Line 22 — the `App` function: a component is a function that returns what to draw.
- Lines 23–24 — `return (` and `<Routes>`, the container that picks the **one** route matching the address.
- Line 25 — `/login` draws the login page.
- Line 26 — `/register` draws the register page. These two are public.
- Line 27 — a comment: everything below needs a logged-in user.
- Line 28 — a `Route` with **no path** and the element `RequireAuth`: a pure frame. If the user is logged in it draws whatever matched inside; otherwise it redirects to login.
- Line 29 — another path-less frame, `AppLayout`: it draws the top bar and, below it, the matched child.
- Line 30 — `/` (the home page) draws the wallets list.
- Line 31 — `/notifications` draws the notifications page.
- Line 32 — `/profile` draws the profile page.
- Line 33 — `/wallets/:walletId` draws `WalletLayout`. The `:walletId` is a **placeholder**: `/wallets/1` and `/wallets/7` both match, and the screen reads the number with `useParams`.
- Line 34 — `index`: the child that matches when the address is exactly `/wallets/1`; it shows the dashboard.
- Line 35 — `/wallets/1/expenses` draws the expenses list.
- Line 36 — `/wallets/1/expenses/new` draws the expense form (adding).
- Line 37 — `/wallets/1/expenses/5` draws the **same** form component (editing expense 5). Because `new` is a fixed word and `:expenseId` a placeholder, the router prefers the fixed word for the address `.../new`.
- Lines 38–43 — balances, budgets, recurring, import, members and activity, one screen each.
- Line 44 — closes the wallet route.
- Lines 45–46 — close `AppLayout` and `RequireAuth`.
- Line 47 — `path="*"` matches **any other** address and redirects to `/`. `replace` swaps the history entry, so the Back button does not return to the bad address.
- Lines 48–49 — closes `Routes` and the function.
- Line 50 — closes the file.

**Who uses this file:** [`frontend/src/main.tsx`](03%20code%20walkthrough_11.md#94-frontendsrcmaintsx-where-the-frontend-starts).

### Connecting back

[react doc 04 section 2](../../react/docs/04%20routing.md#2-routes) and [react doc 04 section 3](../../react/docs/04%20routing.md#3-nested-routes-and-outlet) taught routes and nested routes. The three frames are [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen), [`frontend/src/components/AppLayout.tsx`](03%20code%20walkthrough_12.md#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen) and [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs); the 14 screens are in [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page) and the other page files. Doc 1 [section 4](01%20app%20overview.md#4-the-screens) lists the screens as a person sees them.

---

## 96. `frontend/src/styles.css`: the one stylesheet for the whole app

### Simple version

CSS says **how things look**: colours, sizes, spacing, borders. The screens do not describe their own looks; they only attach a **class name** (for example `className="card"`), and this file says what `.card` looks like. One file, one look for the whole app.

### Real-life example

A uniform and dress code. The screens just say "this one is a manager" (a class name); the dress code, kept in one place, says what a manager wears. To change the look of every manager, you change one line of the dress code.

### Real-world use case

Keeping the looks in one file keeps screens consistent. The colours are kept in **variables** at the top, so changing `--accent` once changes every button, link and active tab.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  /* one stylesheet for the whole app; components pick styles with className (react doc 01 section 7) */
 2  :root {
 3    --bg: #f6f7f9;
 4    --card: #ffffff;
 5    --text: #1f2328;
 6    --muted: #6b7280;
 7    --line: #e3e6ea;
 8    --accent: #2f6fde;
 9    --green: #1a7f37;
10    --red: #c62828;
11    --orange: #c56a00;
12    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
13    color: var(--text);
14    background: var(--bg);
15  }
16  
17  * { box-sizing: border-box; }
18  body { margin: 0; }
19  h1 { font-size: 1.5rem; margin: 0.5rem 0 1rem; }
20  h2 { font-size: 1.1rem; margin: 0 0 0.75rem; }
21  h3 { font-size: 1rem; margin: 1rem 0 0.5rem; }
22  a { color: var(--accent); }
23  
24  .topbar { display: flex; align-items: center; justify-content: space-between; padding: 0.75rem 1.5rem; background: var(--card); border-bottom: 1px solid var(--line); }
25  .topbar nav { display: flex; gap: 1.25rem; align-items: center; }
26  .topbar a { text-decoration: none; }
27  .brand { font-weight: 700; font-size: 1.1rem; color: var(--text) !important; }
28  .badge { background: var(--red); color: white; border-radius: 999px; padding: 0 0.45rem; margin-left: 0.3rem; font-size: 0.8rem; }
29  
30  .page { max-width: 960px; margin: 0 auto; padding: 1rem 1.5rem 3rem; }
31  .card { display: block; background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 1rem 1.25rem; margin: 0 0 1rem; color: inherit; text-decoration: none; }
32  .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 1rem; margin-bottom: 1rem; }
33  .wallet-card:hover { border-color: var(--accent); }
34  .wallet-card.archived { opacity: 0.65; }
35  .auth-box { max-width: 360px; margin: 4rem auto; background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 1.5rem; }
36  
37  .wallet-head { display: flex; align-items: center; gap: 0.75rem; }
38  .tabs { display: flex; flex-wrap: wrap; gap: 0.25rem; border-bottom: 1px solid var(--line); margin-bottom: 1rem; }
39  .tabs a { padding: 0.5rem 0.8rem; text-decoration: none; color: var(--muted); border-bottom: 2px solid transparent; }
40  .tabs a.active { color: var(--text); border-bottom-color: var(--accent); font-weight: 600; }
41  
42  .role { font-size: 0.75rem; padding: 0.1rem 0.5rem; border-radius: 999px; background: #eef1f5; text-transform: uppercase; letter-spacing: 0.03em; }
43  .role.owner { background: #e8f0fe; color: var(--accent); }
44  .role.viewer { background: #f3f4f6; color: var(--muted); }
45  
46  form label, fieldset label { display: block; margin-bottom: 0.75rem; font-size: 0.9rem; }
47  label.inline { display: inline-flex; align-items: center; gap: 0.4rem; margin-right: 1rem; }
48  input, select { display: block; width: 100%; margin-top: 0.25rem; padding: 0.45rem 0.6rem; border: 1px solid var(--line); border-radius: 6px; font: inherit; background: white; }
49  input[type="checkbox"], input[type="radio"] { display: inline; width: auto; margin: 0; }
50  .row input, .row select, label.inline input { width: auto; margin-top: 0; display: inline-block; }
51  input.short { width: 7.5rem; }
52  fieldset { border: none; padding: 0; margin: 0; }
53  fieldset.split { border: 1px solid var(--line); border-radius: 8px; padding: 0.75rem 1rem; margin-bottom: 1rem; }
54  .filters { display: flex; flex-wrap: wrap; gap: 0 1rem; align-items: end; }
55  .filters label { margin-bottom: 0.5rem; }
56  
57  button, .button { display: inline-block; padding: 0.45rem 0.9rem; border: none; border-radius: 6px; background: var(--accent); color: white; font: inherit; cursor: pointer; text-decoration: none; margin: 0 0.5rem 0.5rem 0; }
58  button:disabled { opacity: 0.5; cursor: default; }
59  button.secondary { background: #eef1f5; color: var(--text); }
60  button.danger { background: var(--red); }
61  button.link { background: none; color: var(--accent); padding: 0 0.4rem; margin: 0; }
62  
63  .row { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem; }
64  .grow { flex: 1; }
65  .muted { color: var(--muted); }
66  .big { font-size: 1.3rem; }
67  .error { background: #fdecec; color: var(--red); padding: 0.5rem 0.75rem; border-radius: 6px; }
68  .notice { background: #fff6e5; color: var(--orange); padding: 0.5rem 0.75rem; border-radius: 6px; }
69  .alert { background: #fdecec; color: var(--red); padding: 0.5rem 0.75rem; border-radius: 6px; font-weight: 600; }
70  
71  .money.positive { color: var(--green); }
72  .money.negative { color: var(--red); }
73  table { width: 100%; border-collapse: collapse; background: var(--card); margin-bottom: 1rem; }
74  th, td { text-align: left; padding: 0.5rem 0.6rem; border-bottom: 1px solid var(--line); font-size: 0.92rem; }
75  th { color: var(--muted); font-weight: 600; }
76  .num { text-align: right; white-space: nowrap; }
77  tr.deleted td { color: var(--muted); text-decoration: line-through; }
78  tr.clickable { cursor: pointer; }
79  tr.detail td { color: var(--muted); font-size: 0.85rem; }
80  
81  .budget { margin-bottom: 0.75rem; }
82  .bar { height: 8px; background: #eef1f5; border-radius: 999px; overflow: hidden; }
83  .bar-fill { height: 100%; background: var(--green); }
84  .bar-fill.warn { background: var(--orange); }
85  .bar-fill.over { background: var(--red); }
86  
87  .pager { display: flex; align-items: center; gap: 1rem; }
88  .timeline, .notifications { list-style: none; padding: 0; }
89  .timeline li, .notifications li { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 0.6rem 0.9rem; margin-bottom: 0.5rem; }
90  .change { font-size: 0.85rem; color: var(--muted); margin-left: 1rem; }
91  .notifications li { cursor: pointer; }
92  .notifications li.unread { border-left: 4px solid var(--accent); font-weight: 600; }
```

**What each line does:**

- Line 1 — a comment: one stylesheet for the whole app; components choose styles with `className`.
- Line 2 — `:root {` selects the top of the page, so what is defined here is available everywhere.
- Lines 3–11 — **custom properties** (CSS variables): a background grey `--bg`, white cards `--card`, near-black text `--text`, grey secondary text `--muted`, light grey lines `--line`, the blue `--accent`, green for money owed to you, red for debts and errors, and orange for warnings. Anywhere below, `var(--accent)` means "use the blue".
- Line 12 — the font: the system's own font, so each computer uses its familiar one (`Segoe UI` on Windows).
- Lines 13–14 — the default text colour and the page background use the variables above.
- Line 15 — closes `:root`.
- Line 17 — `* { box-sizing: border-box; }` makes a box's width **include** its padding and border, so sizes add up the way you expect.
- Line 18 — `body { margin: 0; }` removes the browser's default margin around the page.
- Lines 19–21 — the sizes and spacing of the three heading levels.
- Line 22 — links use the accent colour.
- Line 24 — `.topbar`: the top bar is a row (`display: flex`) with its items spread to both ends, a white background and a thin line underneath.
- Line 25 — `.topbar nav`: the links inside the bar sit in a row with gaps.
- Line 26 — `.topbar a`: no underline on links in the bar.
- Line 27 — `.brand`: the app's name is bold and in the text colour. `!important` beats the blue link colour from line 22.
- Line 28 — `.badge`: the red pill with the unread count; `border-radius: 999px` makes the ends fully round.
- Line 30 — `.page`: the content column, at most 960 pixels wide and centred (`margin: 0 auto`).
- Line 31 — `.card`: a white box with a thin border, rounded corners and padding. `display: block` and `color: inherit` let a whole card be a link without looking like one.
- Line 32 — `.cards`: a **grid** of cards: as many columns as fit, each at least 260 pixels wide, so it adapts to the screen width.
- Line 33 — `.wallet-card:hover`: the border turns blue when the mouse is over a wallet card.
- Line 34 — `.wallet-card.archived`: an archived wallet is drawn faded (`opacity: 0.65`).
- Line 35 — `.auth-box`: the small centred box for the login and register screens.
- Line 37 — `.wallet-head`: the wallet's name and role badge in a row.
- Line 38 — `.tabs`: the row of wallet tabs (Dashboard, Expenses, ...), with a line under it.
- Line 39 — `.tabs a`: each tab is grey with an invisible bottom border.
- Line 40 — `.tabs a.active`: the current tab is darker, bold and has a blue bottom border. React Router adds the class `active` to the matching link by itself.
- Line 42 — `.role`: the small rounded label with the role in capitals.
- Lines 43–44 — `.role.owner` is tinted blue, `.role.viewer` is grey.
- Line 46 — `form label, fieldset label`: each label is on its own line.
- Line 47 — `label.inline`: a label that sits beside the next one (the radio buttons).
- Line 48 — `input, select`: full-width boxes with a border and rounded corners that use the page's font.
- Line 49 — checkboxes and radio buttons stay small and inline instead of full width.
- Line 50 — inside a `.row`, and in inline labels, inputs shrink to their content.
- Line 51 — `input.short`: a narrow box for amounts.
- Line 52 — `fieldset` loses its default frame.
- Line 53 — `fieldset.split`: the split editor gets a rounded border of its own.
- Lines 54–55 — `.filters`: the filter boxes wrap into rows, aligned at the bottom, with a small gap under each label.
- Line 57 — `button, .button`: every button is a blue, rounded block with white text and a pointer cursor; `.button` makes a link look the same.
- Line 58 — a disabled button is faded.
- Lines 59–61 — `.secondary` (light grey), `.danger` (red) and `.link` (looks like a plain blue word) are the button variants.
- Line 63 — `.row`: items in a line that wraps.
- Line 64 — `.grow`: takes all the free space in a row.
- Line 65 — `.muted`: grey text.
- Line 66 — `.big`: larger text for key numbers.
- Lines 67–69 — `.error` (red on pink), `.notice` (orange on cream) and `.alert` (bold red on pink): the three message boxes.
- Lines 71–72 — `.money.positive` is green and `.money.negative` is red: the screen adds these classes by the sign of the amount.
- Line 73 — `table`: full width, white, with collapsed borders.
- Line 74 — `th, td`: left-aligned cells with a thin line under each row.
- Line 75 — `th`: header cells are grey and semi-bold.
- Line 76 — `.num`: numbers align to the right and never wrap.
- Line 77 — `tr.deleted td`: a deleted expense is grey with a line through it.
- Line 78 — `tr.clickable`: a clickable row shows the pointer cursor.
- Line 79 — `tr.detail td`: the detail row under an expense is small and grey.
- Line 81 — `.budget`: space under each budget block.
- Line 82 — `.bar`: the grey track of a budget bar: 8 pixels high, with rounded ends.
- Line 83 — `.bar-fill`: the filled part is green and takes the full height of the track.
- Lines 84–85 — `.warn` turns the fill orange (80% passed) and `.over` red (100% reached).
- Line 87 — `.pager`: the Previous / Next row.
- Line 88 — `.timeline, .notifications`: lists with no bullets and no padding.
- Line 89 — each list item becomes a small card.
- Line 90 — `.change`: the old to new values in the activity list are small, grey and indented.
- Line 91 — `.notifications li`: notification rows show the pointer cursor.
- Line 92 — `.notifications li.unread`: an unread notification has a thick blue bar on the left and bold text.

**Who uses this file:** nothing imports it; it is started or read directly (`main.tsx` imports it (`import "./styles.css"`), and Vite adds it to the page).

### Connecting back

[react doc 01 section 7](../../react/docs/01%20react%20and%20typescript%20basics.md#7-styling-with-classname) explained styling with `className`. `main.tsx` imports this file (line 7), which is why it applies to every screen. The class names (`.card`, `.badge`, `.tabs`, `.bar-fill`) appear in the screens in parts 12 to 14.

---

## Folder: `frontend/src/api/` (3 files)

Everything about talking to the backend: the one function that sends requests, one named function per endpoint, and the types of the data.

**The files in this folder, in the order they are explained:**

- [`client.ts`](#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function) — `request()` sends a call with the token, turns the answer into data or an `ApiError`, and `query()` builds URL query strings.
- [`endpoints.ts`](#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint) — the `api` object: a named function for every call the screens make, each one a line that calls `request`.
- [`types.ts`](#99-frontendsrcapitypests-the-shapes-of-everything-the-backend-sends-and-accepts) — one TypeScript type for each backend schema, plus the types of the live websocket messages.

## 97. `frontend/src/api/client.ts`: every request to the backend goes through one function

### Simple version

Every screen needs to talk to the backend, and every call needs the same chores: add the login token, send JSON, read the answer, and handle errors. This file does those chores **once**, in a function called `request`, so no screen repeats them. It also keeps the token in the browser's `localStorage`.

### Real-life example

A single post-office counter that every letter goes through. It puts the stamp (the token) on every envelope, and when a letter comes back marked "refused" it tells the sender in one standard way.

### Real-world use case

A shared request function is how real apps stay consistent: the token is added in one place, the error shape is understood in one place, and an expired login is handled in one place instead of in 15 screens.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  // every request to the backend goes through request() below (react doc 06 section 1)
 2  
 3  // where the backend runs; a .env file can change it (react doc 07 section 5)
 4  export const API_URL: string = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
 5  // the same address with ws:// instead of http:// for websockets
 6  export const WS_URL = API_URL.replace(/^http/, "ws");
 7  
 8  const TOKEN_KEY = "shared_wallet_token";
 9  
10  // the jwt lives in localStorage so a page refresh doesn't log you out (react doc 06 section 2)
11  export function getToken(): string | null {
12    return localStorage.getItem(TOKEN_KEY);
13  }
14  
15  export function setToken(token: string): void {
16    localStorage.setItem(TOKEN_KEY, token);
17  }
18  
19  export function clearToken(): void {
20    localStorage.removeItem(TOKEN_KEY);
21  }
22  
23  // an error the backend sent back: {"error": code, "detail": message} (react doc 06 section 3)
24  export class ApiError extends Error {
25    status: number;
26    code: string;
27  
28    constructor(status: number, code: string, message: string) {
29      super(message);
30      this.status = status;
31      this.code = code;
32    }
33  }
34  
35  // set by the auth provider: what to do when the token is rejected
36  let onUnauthorized: () => void = () => {};
37  
38  export function setUnauthorizedHandler(handler: () => void): void {
39    onUnauthorized = handler;
40  }
41  
42  type Body = object | FormData | URLSearchParams | undefined;
43  
44  // sends one request with the token, turns the json answer into T, or throws ApiError
45  // withToken is false only for logging in, so a wrong password can't look like an expired session
46  export async function request<T>(method: string, path: string, body?: Body, withToken = true): Promise<T> {
47    const headers: Record<string, string> = {};
48    const token = withToken ? getToken() : null;
49    if (token) headers.Authorization = `Bearer ${token}`;
50    let payload: BodyInit | undefined;
51    if (body instanceof FormData || body instanceof URLSearchParams) {
52      // the browser sets the right content-type (multipart or form) itself
53      payload = body;
54    } else if (body !== undefined) {
55      headers["Content-Type"] = "application/json";
56      payload = JSON.stringify(body);
57    }
58  
59    let response: Response;
60    try {
61      response = await fetch(API_URL + path, { method, headers, body: payload });
62    } catch {
63      throw new ApiError(0, "network", "Can't reach the server. Is the backend running?");
64    }
65    if (response.status === 204) return undefined as T;
66    const data = await response.json().catch(() => null);
67    if (!response.ok) {
68      if (response.status === 401 && token) onUnauthorized();
69      throw new ApiError(response.status, data?.error ?? "error", data?.detail ?? response.statusText);
70    }
71    return data as T;
72  }
73  
74  // turns {a: 1, b: undefined} into "?a=1", skipping empty values
75  export function query(params: Record<string, string | number | boolean | undefined | null>): string {
76    const search = new URLSearchParams();
77    for (const [key, value] of Object.entries(params)) {
78      if (value !== undefined && value !== null && value !== "" && value !== false) search.set(key, String(value));
79    }
80    const text = search.toString();
81    return text ? `?${text}` : "";
82  }
```

**What each line does:**

- Line 1 — a comment: every request goes through `request()` below.
- Line 3 — a comment: where the backend runs.
- Line 4 — `API_URL` is the value of `VITE_API_URL` from a `.env` file; `??` means "if that is missing, use `http://localhost:8000`". `import.meta.env` is how Vite gives settings to the browser code.
- Line 5 — a comment: the same address for websockets.
- Line 6 — `WS_URL`: the regular expression `/^http/` matches `http` at the **start** and replaces it with `ws`, so `http://localhost:8000` becomes `ws://localhost:8000` (and `https` becomes `wss`).
- Line 8 — `TOKEN_KEY`, the name under which the token is saved in the browser.
- Line 10 — a comment: the token lives in `localStorage` so a page refresh does not log you out.
- Lines 11–13 — `getToken` returns the saved token, or `null` if there is none.
- Lines 15–17 — `setToken` saves it.
- Lines 19–21 — `clearToken` deletes it (used on logout and on an expired login).
- Line 23 — a comment: the error shape from the backend.
- Line 24 — `class ApiError extends Error`: a special kind of error that carries more than a message.
- Lines 25–26 — it also holds the HTTP `status` (404, 409, ...) and the backend's error `code` (`not_found`, `conflict`, ...).
- Lines 28–32 — the constructor: it passes the message to `Error` with `super(message)` and stores the status and code.
- Line 33 — closes the class.
- Line 35 — a comment: the auth provider sets a function that runs when the token is rejected.
- Line 36 — `onUnauthorized`: by default a function that does nothing.
- Lines 38–40 — `setUnauthorizedHandler` replaces it. `AuthContext` calls this once at start-up.
- Line 42 — the type `Body`: what `request` accepts as a body: an object (sent as JSON), `FormData` (a file upload), `URLSearchParams` (a form), or nothing.
- Lines 44–45 — comments: `request` sends one request and returns the answer as type `T` or throws `ApiError`. `withToken` is false only for logging in, so that a wrong password cannot look like an expired session.
- Line 46 — the function itself: `request<T>(method, path, body?, withToken = true)`. It is `async`, so it returns a promise.
- Line 47 — an empty set of headers.
- Line 48 — the token, or `null` when `withToken` is false.
- Line 49 — if there is a token, add the header `Authorization: Bearer <token>`.
- Line 50 — `payload` will hold what goes in the request body.
- Lines 51–53 — for `FormData` or `URLSearchParams`, send the object as it is. The comment: the browser then sets the right `Content-Type` itself (multipart with its boundary, or form encoding).
- Lines 54–56 — otherwise, if there is a body, set `Content-Type: application/json` and turn the object into JSON text.
- Line 57 — closes the `if`.
- Line 59 — `response` is declared first so it can be used after the `try`.
- Lines 60–61 — `fetch(API_URL + path, ...)` sends the request and waits for the answer.
- Lines 62–63 — if `fetch` itself fails (the server is off, no network), throw an `ApiError` with status `0`, code `network` and a friendly message: `Can't reach the server. Is the backend running?`
- Line 64 — closes the `try`.
- Line 65 — a 204 answer means "done, nothing to send back": return `undefined`.
- Line 66 — otherwise read the body as JSON; if it is not valid JSON, `.catch(() => null)` gives `null` instead of crashing.
- Line 67 — if the status is an error (not 200 to 299):
- Line 68 — for a 401 **and only if a token was sent**, call the unauthorised handler: the saved login has expired or is wrong, so the app logs out.
- Line 69 — throw `ApiError(status, data.error, data.detail)`; if the body has no such fields, use the code `error` and the browser's status text instead.
- Line 70 — closes the `if`.
- Line 71 — a good answer: return the data as type `T`.
- Line 72 — closes the function.
- Line 74 — a comment: `query` turns `{a: 1, b: undefined}` into `?a=1`.
- Line 75 — `query(params)`: it accepts text, numbers, true/false, `undefined` and `null`.
- Line 76 — `URLSearchParams` is the browser's tool that builds and escapes query strings.
- Lines 77–79 — for each pair, skip `undefined`, `null`, the empty string and `false`, and add the rest as text. The number `0` is kept; `false` is skipped, so a filter such as `include_deleted: false` is simply left out of the address.
- Line 80 — the finished text, for example `a=1&b=2`.
- Lines 81–82 — if there is any text, put `?` in front; if not, return the empty string. Line 82 closes the function.

**Who uses this file:** [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), [`frontend/src/hooks/useSocket.ts`](03%20code%20walkthrough_12.md#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense).

### Connecting back

[react doc 06 section 1](../../react/docs/06%20talking%20to%20the%20backend.md#1-one-fetch-wrapper) built this wrapper, [react doc 06 section 2](../../react/docs/06%20talking%20to%20the%20backend.md#2-keeping-the-token) the token storage, [react doc 06 section 3](../../react/docs/06%20talking%20to%20the%20backend.md#3-errors-and-401) the errors and the 401, and [react doc 06 section 6](../../react/docs/06%20talking%20to%20the%20backend.md#6-uploading-a-file-with-formdata) the FormData upload. The error shape `{"error", "detail"}` is the one the backend's handlers send ([`backend/app/core/errors.py`](03%20code%20walkthrough_1.md#6-backendappcoreerrorspy-the-errors-the-app-can-answer-with)). Doc 4 follows a request from this function to the database.

---

## 98. `frontend/src/api/endpoints.ts`: one function per backend endpoint

### Simple version

Screens should not build web addresses by hand. This file gives each backend endpoint a **name**: `api.addExpense(1, data)` means "POST to `/wallets/1/expenses`". The screens just call the named function and never see an address or an HTTP method.

### Real-life example

A phone's contact list. You tap "Mum", you do not dial the number each time. If the number changes, only the contact changes.

### Real-world use case

If the backend changes an address, you fix **one line** here and every screen keeps working. It also makes the types flow: `api.balances(1)` is known to return `{ balances: Balance[]; suggestions: Suggestion[] }`, so the editor catches a misspelt field.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  import { query, request } from "./client";
  2  import type {
  3    Activity, Balance, BudgetStatus, Category, Dashboard, Expense, ExpenseIn, ImportJob, Invite, Member, MonthlyReport,
  4    Notification, Page, RecurringBill, RecurringIn, Role, Settlement, SettlementIn, Suggestion, User, Wallet, WalletCard,
  5  } from "./types";
  6  
  7  // one function per backend endpoint, so pages never build urls themselves
  8  
  9  export interface ExpenseFilters {
 10    date_from?: string;
 11    date_to?: string;
 12    category_id?: number;
 13    paid_by_id?: number;
 14    amount_min?: number;
 15    amount_max?: number;
 16    q?: string;
 17    include_deleted?: boolean;
 18  }
 19  
 20  const w = (walletId: number) => `/wallets/${walletId}`;
 21  
 22  export const api = {
 23    // auth
 24    register: (data: { username: string; display_name: string; email: string; password: string }) =>
 25      request<User>("POST", "/auth/register", data),
 26    // the oauth2 password flow wants form fields, not json (fastapi doc 07)
 27    login: (username: string, password: string) =>
 28      request<{ access_token: string }>("POST", "/auth/token", new URLSearchParams({ username, password }), false),
 29    me: () => request<User>("GET", "/auth/me"),
 30    updateMe: (display_name: string) => request<User>("PATCH", "/auth/me", { display_name }),
 31    changePassword: (old_password: string, new_password: string) =>
 32      request<void>("POST", "/auth/me/password", { old_password, new_password }),
 33  
 34    // wallets
 35    myWallets: () => request<WalletCard[]>("GET", "/wallets"),
 36    createWallet: (name: string, description: string) => request<Wallet>("POST", "/wallets", { name, description }),
 37    wallet: (id: number) => request<Wallet>("GET", w(id)),
 38    updateWallet: (id: number, data: { name?: string; description?: string }) => request<Wallet>("PATCH", w(id), data),
 39    archiveWallet: (id: number, archived: boolean) => request<Wallet>("PUT", `${w(id)}/archive`, { archived }),
 40    dashboard: (id: number) => request<Dashboard>("GET", `${w(id)}/dashboard`),
 41  
 42    // members and invites
 43    members: (id: number) => request<Member[]>("GET", `${w(id)}/members`),
 44    changeRole: (id: number, userId: number, role: Role) => request<Member>("PATCH", `${w(id)}/members/${userId}`, { role }),
 45    removeMember: (id: number, userId: number) => request<void>("DELETE", `${w(id)}/members/${userId}`),
 46    leave: (id: number) => request<void>("POST", `${w(id)}/leave`),
 47    transferOwnership: (id: number, user_id: number) => request<void>("POST", `${w(id)}/transfer-ownership`, { user_id }),
 48    invite: (id: number, username: string, role: Role) => request<Invite>("POST", `${w(id)}/invites`, { username, role }),
 49    walletInvites: (id: number) => request<Invite[]>("GET", `${w(id)}/invites`),
 50    cancelInvite: (id: number, inviteId: number) => request<void>("DELETE", `${w(id)}/invites/${inviteId}`),
 51    myInvites: () => request<Invite[]>("GET", "/invites"),
 52    acceptInvite: (inviteId: number) => request<void>("POST", `/invites/${inviteId}/accept`),
 53    declineInvite: (inviteId: number) => request<void>("POST", `/invites/${inviteId}/decline`),
 54  
 55    // categories
 56    categories: (id: number) => request<Category[]>("GET", `${w(id)}/categories`),
 57    addCategory: (id: number, name: string) => request<Category>("POST", `${w(id)}/categories`, { name }),
 58    updateCategory: (id: number, categoryId: number, data: { name?: string; hidden?: boolean }) =>
 59      request<Category>("PATCH", `${w(id)}/categories/${categoryId}`, data),
 60  
 61    // expenses
 62    expenses: (id: number, filters: ExpenseFilters, page: number) =>
 63      request<Page<Expense>>("GET", `${w(id)}/expenses${query({ ...filters, page })}`),
 64    expense: (id: number, expenseId: number) => request<Expense>("GET", `${w(id)}/expenses/${expenseId}`),
 65    addExpense: (id: number, data: ExpenseIn) => request<Expense>("POST", `${w(id)}/expenses`, data),
 66    editExpense: (id: number, expenseId: number, data: ExpenseIn & { version: number }) =>
 67      request<Expense>("PUT", `${w(id)}/expenses/${expenseId}`, data),
 68    deleteExpense: (id: number, expenseId: number) => request<void>("DELETE", `${w(id)}/expenses/${expenseId}`),
 69  
 70    // balances and settle-ups
 71    balances: (id: number) => request<{ balances: Balance[]; suggestions: Suggestion[] }>("GET", `${w(id)}/balances`),
 72    settlements: (id: number) => request<Settlement[]>("GET", `${w(id)}/settlements`),
 73    recordPayment: (id: number, data: SettlementIn) => request<Settlement>("POST", `${w(id)}/settlements`, data),
 74    deletePayment: (id: number, settlementId: number) => request<void>("DELETE", `${w(id)}/settlements/${settlementId}`),
 75  
 76    // budgets and the monthly report
 77    budgets: (id: number, month?: string) => request<{ month: string; items: BudgetStatus[] }>("GET", `${w(id)}/budgets${query({ month })}`),
 78    setBudget: (id: number, categoryId: number, limit_paise: number) =>
 79      request<{ month: string; items: BudgetStatus[] }>("PUT", `${w(id)}/budgets/${categoryId}`, { limit_paise }),
 80    removeBudget: (id: number, categoryId: number) => request<void>("DELETE", `${w(id)}/budgets/${categoryId}`),
 81    monthlyReport: (id: number, month: string) => request<MonthlyReport>("GET", `${w(id)}/reports/monthly${query({ month })}`),
 82  
 83    // recurring bills
 84    recurring: (id: number) => request<RecurringBill[]>("GET", `${w(id)}/recurring`),
 85    addRecurring: (id: number, data: RecurringIn) => request<RecurringBill>("POST", `${w(id)}/recurring`, data),
 86    editRecurring: (id: number, billId: number, data: RecurringIn) => request<RecurringBill>("PUT", `${w(id)}/recurring/${billId}`, data),
 87    setRecurringStatus: (id: number, billId: number, status: RecurringBill["status"]) =>
 88      request<RecurringBill>("PATCH", `${w(id)}/recurring/${billId}/status`, { status }),
 89  
 90    // imports: the file travels as multipart form data (react doc 06 section 6)
 91    imports: (id: number) => request<ImportJob[]>("GET", `${w(id)}/imports`),
 92    uploadStatement: (id: number, file: File) => {
 93      const form = new FormData();
 94      form.append("file", file);
 95      return request<ImportJob>("POST", `${w(id)}/imports`, form);
 96    },
 97  
 98    // history and the bell
 99    activity: (id: number, filters: { actor_id?: number; action?: string }, page: number) =>
100      request<Page<Activity>>("GET", `${w(id)}/activity${query({ ...filters, page })}`),
101    notifications: () => request<{ items: Notification[]; unread: number }>("GET", "/notifications"),
102    markRead: (notificationId: number) => request<void>("POST", `/notifications/${notificationId}/read`),
103    markAllRead: () => request<void>("POST", "/notifications/read-all"),
104  };
```

**What each line does:**

- Line 1 — `query` and `request` from `client.ts`.
- Lines 2–5 — `import type`: the type names the functions use (`Expense`, `Page`, ...). `import type` is erased when the app is built; it exists only for the type checker.
- Line 7 — a comment: one function per backend endpoint, so pages never build URLs themselves.
- Lines 9–18 — `ExpenseFilters`: the optional filters of the expenses list. Each has a `?` (may be missing) and matches a query parameter of `GET /wallets/{id}/expenses`.
- Line 20 — `w`, a tiny helper: `w(3)` gives `/wallets/3`, to keep the lines short.
- Line 22 — `export const api = {`: one object that holds every function.
- Line 23 — a comment for the group: auth.
- Lines 24–25 — `register(data)`: `POST /auth/register` with JSON; it returns a `User`.
- Line 26 — a comment: the OAuth2 login wants **form fields**, not JSON (the lesson of fastapi doc 07).
- Lines 27–28 — `login(username, password)`: `POST /auth/token` with a `URLSearchParams` body (a form) and `withToken` set to `false`. It returns `{ access_token }`.
- Line 29 — `me()`: `GET /auth/me`.
- Line 30 — `updateMe(display_name)`: `PATCH /auth/me`.
- Lines 31–32 — `changePassword(old, new)`: `POST /auth/me/password`; returns nothing (`void`).
- Line 34 — a comment: wallets.
- Line 35 — `myWallets()`: `GET /wallets`, a list of `WalletCard`.
- Line 36 — `createWallet(name, description)`: `POST /wallets`.
- Line 37 — `wallet(id)`: `GET /wallets/{id}`.
- Line 38 — `updateWallet(id, data)`: `PATCH` with a name and/or a description.
- Line 39 — `archiveWallet(id, archived)`: `PUT /wallets/{id}/archive`.
- Line 40 — `dashboard(id)`: `GET /wallets/{id}/dashboard`.
- Line 42 — a comment: members and invites.
- Line 43 — `members(id)`: `GET .../members`.
- Line 44 — `changeRole(id, userId, role)`: `PATCH .../members/{userId}`.
- Line 45 — `removeMember(id, userId)`: `DELETE .../members/{userId}`.
- Line 46 — `leave(id)`: `POST .../leave`.
- Line 47 — `transferOwnership(id, user_id)`: `POST .../transfer-ownership`.
- Line 48 — `invite(id, username, role)`: `POST .../invites`.
- Line 49 — `walletInvites(id)`: `GET .../invites`, the wallet's pending invites.
- Line 50 — `cancelInvite(id, inviteId)`: `DELETE .../invites/{inviteId}`.
- Line 51 — `myInvites()`: `GET /invites`, the invites addressed to me.
- Lines 52–53 — `acceptInvite` and `declineInvite`: `POST /invites/{id}/accept` and `/decline`.
- Line 55 — a comment: categories.
- Line 56 — `categories(id)`: `GET .../categories`.
- Line 57 — `addCategory(id, name)`: `POST`.
- Lines 58–59 — `updateCategory(id, categoryId, data)`: `PATCH` a new name and/or `hidden`.
- Line 61 — a comment: expenses.
- Lines 62–63 — `expenses(id, filters, page)`: `GET .../expenses` followed by `query({ ...filters, page })`, which spreads all the filters and the page number into one query string such as `?page=2&q=milk`.
- Line 64 — `expense(id, expenseId)`: one expense.
- Line 65 — `addExpense(id, data)`: `POST` an `ExpenseIn`.
- Lines 66–67 — `editExpense(id, expenseId, data)`: `PUT` an `ExpenseIn` **plus** the `version` the screen loaded (for the optimistic lock).
- Line 68 — `deleteExpense(id, expenseId)`: `DELETE`.
- Line 70 — a comment: balances and settle-ups.
- Line 71 — `balances(id)`: the balances and the suggested payments.
- Line 72 — `settlements(id)`: the recorded payments.
- Line 73 — `recordPayment(id, data)`: `POST` a payment.
- Line 74 — `deletePayment(id, settlementId)`: `DELETE`.
- Line 76 — a comment: budgets and the report.
- Line 77 — `budgets(id, month?)`: the month's budget bars; the month is optional.
- Lines 78–79 — `setBudget(id, categoryId, limit_paise)`: `PUT .../budgets/{categoryId}`.
- Line 80 — `removeBudget(id, categoryId)`: `DELETE`.
- Line 81 — `monthlyReport(id, month)`: `GET .../reports/monthly?month=2027-01`.
- Line 83 — a comment: recurring bills.
- Line 84 — `recurring(id)`: the wallet's bills.
- Line 85 — `addRecurring(id, data)`: `POST`.
- Line 86 — `editRecurring(id, billId, data)`: `PUT`.
- Lines 87–88 — `setRecurringStatus(id, billId, status)`: `PATCH .../status`; the type `RecurringBill["status"]` means exactly `"active" | "paused" | "stopped"`.
- Line 90 — a comment: imports, with the file as multipart form data.
- Line 91 — `imports(id)`: the wallet's import jobs.
- Lines 92–96 — `uploadStatement(id, file)`: it builds a `FormData` (line 93), adds the file under the name `file` (94, the name the backend reads) and posts it (95). Line 96 closes the function.
- Line 98 — a comment: history and the bell.
- Lines 99–100 — `activity(id, filters, page)`: `GET .../activity` with the filters and the page.
- Line 101 — `notifications()`: `GET /notifications`.
- Line 102 — `markRead(notificationId)`: `POST /notifications/{id}/read`.
- Line 103 — `markAllRead()`: `POST /notifications/read-all`.
- Line 104 — closes the object.

**Who uses this file:** [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), [`frontend/src/auth/BellContext.tsx`](03%20code%20walkthrough_11.md#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar), [`frontend/src/pages/ActivityPage.tsx`](03%20code%20walkthrough_14.md#123-frontendsrcpagesactivitypagetsx-screen-12-the-activity-history), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/BudgetsPage.tsx`](03%20code%20walkthrough_13.md#119-frontendsrcpagesbudgetspagetsx-screen-8-budgets-and-the-monthly-report), [`frontend/src/pages/DashboardPage.tsx`](03%20code%20walkthrough_12.md#115-frontendsrcpagesdashboardpagetsx-screen-4-the-wallet-dashboard), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/ExpensesPage.tsx`](03%20code%20walkthrough_13.md#116-frontendsrcpagesexpensespagetsx-screen-5-the-expenses-list), [`frontend/src/pages/ImportPage.tsx`](03%20code%20walkthrough_14.md#121-frontendsrcpagesimportpagetsx-screen-10-importing-a-bank-statement), [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), [`frontend/src/pages/RegisterPage.tsx`](03%20code%20walkthrough_12.md#112-frontendsrcpagesregisterpagetsx-screen-2-the-register-page), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs), [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form).

### Connecting back

Each line matches one endpoint in the table of all 49 endpoints in the folder section of part 8, in front of [`backend/app/api/__init__.py`](03%20code%20walkthrough_8.md#58-backendappapi__init__py-the-package-marker) (the two websockets are opened by `useSocket`, not here). The functions are written in the form `request<ReturnType>(METHOD, path, body)` ([`frontend/src/api/client.ts`](03%20code%20walkthrough_11.md#97-frontendsrcapiclientts-every-request-to-the-backend-goes-through-one-function)), and the return types are in [`frontend/src/api/types.ts`](03%20code%20walkthrough_11.md#99-frontendsrcapitypests-the-shapes-of-everything-the-backend-sends-and-accepts). Doc 4 follows each button to its `api.` call.

---

## 99. `frontend/src/api/types.ts`: the shapes of everything the backend sends and accepts

### Simple version

When the backend answers `{"id": 1, "name": "Flat 302", ...}`, TypeScript has no idea what is inside. This file **describes** each answer: "a Wallet has an id (number), a name (text), ...". With those descriptions the editor can autocomplete `wallet.name` and shout if you write `wallet.nmae`.

### Real-life example

A form template. Every form the backend hands back follows one of these templates, so whoever reads it knows exactly which boxes exist and what kind of thing goes in each.

### Real-world use case

A type does not run at all: it vanishes when the app is built. Its value is during development: whole families of bugs (a typo in a field name, text where a number belongs, forgetting the `null` case) become red underlines instead of bugs a user finds.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
  1  // the shapes the backend sends and accepts, one type per pydantic schema (react doc 01 section 4)
  2  
  3  export type Role = "owner" | "member" | "viewer";
  4  export type SplitType = "equal" | "exact" | "percent";
  5  
  6  export interface User {
  7    id: number;
  8    username: string;
  9    display_name: string;
 10    email: string;
 11  }
 12  
 13  export interface Page<T> {
 14    items: T[];
 15    total: number;
 16    page: number;
 17    page_size: number;
 18  }
 19  
 20  export interface Wallet {
 21    id: number;
 22    name: string;
 23    description: string;
 24    archived: boolean;
 25    created_at: string;
 26    my_role: Role;
 27  }
 28  
 29  export interface WalletCard extends Wallet {
 30    my_balance_paise: number;
 31    member_count: number;
 32  }
 33  
 34  export interface Member {
 35    user_id: number;
 36    username: string;
 37    display_name: string;
 38    role: Role;
 39    balance_paise: number;
 40  }
 41  
 42  export interface Invite {
 43    id: number;
 44    wallet_id: number;
 45    wallet_name: string;
 46    user_id: number;
 47    username: string;
 48    invited_by_name: string;
 49    role: Role;
 50    status: string;
 51    created_at: string;
 52  }
 53  
 54  export interface Category {
 55    id: number;
 56    name: string;
 57    hidden: boolean;
 58  }
 59  
 60  // value is paise for an exact split, basis points (1% = 100) for percent, 0 for equal
 61  export interface ShareIn {
 62    user_id: number;
 63    value: number;
 64  }
 65  
 66  export interface ExpenseIn {
 67    description: string;
 68    amount_paise: number;
 69    expense_date: string;
 70    category_id: number;
 71    paid_by_id: number;
 72    split_type: SplitType;
 73    shares: ShareIn[];
 74  }
 75  
 76  export interface Expense extends ExpenseIn {
 77    id: number;
 78    wallet_id: number;
 79    category_name: string;
 80    paid_by_name: string;
 81    shares: (ShareIn & { name: string; share_paise: number })[];
 82    created_by_id: number | null;
 83    recurring_bill_id: number | null;
 84    import_id: number | null;
 85    deleted: boolean;
 86    version: number;
 87    created_at: string;
 88  }
 89  
 90  export interface Balance {
 91    user_id: number;
 92    name: string;
 93    role: Role | null;
 94    balance_paise: number;
 95  }
 96  
 97  export interface Suggestion {
 98    from_user_id: number;
 99    from_name: string;
100    to_user_id: number;
101    to_name: string;
102    amount_paise: number;
103  }
104  
105  export interface SettlementIn {
106    from_user_id: number;
107    to_user_id: number;
108    amount_paise: number;
109    settled_on: string;
110    note: string;
111  }
112  
113  export interface Settlement extends SettlementIn {
114    id: number;
115    from_name: string;
116    to_name: string;
117    created_by_id: number;
118    deleted: boolean;
119    created_at: string;
120  }
121  
122  export interface BudgetStatus {
123    category_id: number;
124    category_name: string;
125    limit_paise: number;
126    spent_paise: number;
127    percent: number;
128  }
129  
130  export interface Dashboard {
131    month: string;
132    today: string;
133    my_balance_paise: number;
134    budgets: BudgetStatus[];
135    latest_expenses: Expense[];
136  }
137  
138  export interface RecurringIn {
139    description: string;
140    amount_paise: number;
141    category_id: number;
142    paid_by_id: number;
143    split_type: SplitType;
144    shares: ShareIn[];
145    frequency: "monthly" | "weekly";
146    day: number;
147    start_date?: string;
148  }
149  
150  export interface RecurringBill extends RecurringIn {
151    id: number;
152    category_name: string;
153    paid_by_name: string;
154    next_due_date: string;
155    status: "active" | "paused" | "stopped";
156  }
157  
158  export interface ImportJob {
159    id: number;
160    filename: string;
161    status: "pending" | "running" | "done" | "failed";
162    total_rows: number;
163    added: number;
164    skipped: number;
165    problems: { row: number; reason: string }[];
166    uploaded_by_id: number;
167    created_at: string;
168    finished_at: string | null;
169  }
170  
171  export interface Activity {
172    id: number;
173    actor_id: number | null;
174    actor_name: string;
175    action: string;
176    entity_type: string;
177    entity_id: number | null;
178    summary: string;
179    changes: Record<string, [unknown, unknown]>;
180    created_at: string;
181  }
182  
183  export interface Notification {
184    id: number;
185    wallet_id: number | null;
186    kind: string;
187    message: string;
188    link: string;
189    read: boolean;
190    created_at: string;
191  }
192  
193  export interface MonthlyReport {
194    month: string;
195    total_paise: number;
196    expense_count: number;
197    by_category: { category_id: number; name: string; spent_paise: number; limit_paise: number | null; percent: number | null }[];
198    by_person: { user_id: number; name: string; paid_paise: number; share_paise: number; difference_paise: number }[];
199  }
200  
201  // what the backend pushes over a websocket; "type" says which kind it is
202  export type LiveMessage =
203    | { type: "expense_added" | "expense_updated" | "expense_deleted"; expense_id: number }
204    | { type: "budget_alert"; category: string; percent: number; level: number }
205    | { type: "import_progress"; import_id: number; row: number; total: number }
206    | { type: "import_finished"; import_id: number; status: string; added?: number }
207    | { type: "settlement_added" | "settlement_deleted"; settlement_id: number }
208    | { type: "members_changed" | "categories_changed" | "budgets_changed" | "recurring_changed" | "wallet_updated" | "reconnected" }
209    | { type: "notification"; kind: string; message: string };
```

**What each line does:**

- Line 1 — a comment: one type per pydantic schema.
- Line 3 — `Role`: a **union of exact words**: only `"owner"`, `"member"` or `"viewer"` is allowed, so a typo such as `"admin"` is an error.
- Line 4 — `SplitType`: `"equal"`, `"exact"` or `"percent"`.
- Lines 6–11 — `User`: an id, a username, a display name and an email. No password: the backend never sends it.
- Lines 13–18 — `Page<T>`: a **generic** page of anything: `items` (a list of `T`), the `total` count, the current `page` and the `page_size`. `Page<Expense>` is "a page of expenses".
- Lines 20–27 — `Wallet`: id, name, description, `archived` (true or false), `created_at` (a **string**, because JSON has no date type, so dates travel as text) and `my_role`, the role of whoever asked.
- Lines 29–32 — `WalletCard extends Wallet`: everything a `Wallet` has, plus my balance in paise and the member count (the "My wallets" card).
- Lines 34–40 — `Member`: who they are, their role and their balance in the wallet.
- Lines 42–52 — `Invite`: the id, the wallet it is for (id and name), the invited user, who invited them, the role offered, the `status` and when it was made.
- Lines 54–58 — `Category`: id, name and whether it is `hidden`.
- Line 60 — a comment explaining `value`: paise for an exact split, basis points (1% = 100) for a percent split, and `0` for an equal split.
- Lines 61–64 — `ShareIn`: one person's part of a split: their user id and that `value`.
- Lines 66–74 — `ExpenseIn`: what the form **sends** when adding an expense: description, amount in paise, date as text, category id, payer id, the split type and the list of shares.
- Lines 76–88 — `Expense extends ExpenseIn`: what the backend **sends back**: everything above plus the ids and the names, `shares` rewritten so that each one also has a `name` and the computed `share_paise` (the `&` joins two types), `created_by_id`, `recurring_bill_id` and `import_id` (each `number | null`: empty for an expense typed in by hand), `deleted`, the optimistic-lock `version` and `created_at`.
- Lines 90–95 — `Balance`: a person's id, name, role (`null` when the person is no longer a member but still has a balance) and balance in paise.
- Lines 97–103 — `Suggestion`: one suggested payment: from whom, to whom, how much.
- Lines 105–111 — `SettlementIn`: what is sent when recording a payment: payer id, receiver id, amount, date and a note.
- Lines 113–120 — `Settlement extends SettlementIn`: the saved payment, with its id, the two names, who created it, whether it is deleted and when.
- Lines 122–128 — `BudgetStatus`: one budget bar: the category (id and name), the limit, the amount spent and the percent.
- Lines 130–136 — `Dashboard`: the month, today's date, my balance, the budget bars and the latest expenses.
- Lines 138–148 — `RecurringIn`: what is sent for a recurring bill; `start_date?` is optional.
- Lines 150–156 — `RecurringBill extends RecurringIn`: adds the id, the names, the `next_due_date` and the `status` (one of three exact words).
- Lines 158–169 — `ImportJob`: an upload job: file name, `status` (`pending`, `running`, `done` or `failed`), the row counts, the list of `problems` (row number and reason), who uploaded it and when it started and finished (`finished_at` is `null` until it is done).
- Lines 171–181 — `Activity`: one history line: who (`actor_id` is `null` for the app itself), the action code, the kind of thing, a readable `summary` and `changes`, a dictionary from a field name to an `[old, new]` pair.
- Lines 183–191 — `Notification`: id, wallet, `kind`, message, the `link` to open, whether it is `read` and when.
- Lines 193–199 — `MonthlyReport`: the month, the total, the count, and two lists: spending `by_category` (with `limit_paise` and `percent` possibly `null` when there is no budget) and `by_person` (paid, share and the difference).
- Line 201 — a comment: what the backend pushes over a websocket; `type` says which kind.
- Lines 202–209 — `LiveMessage`, a **union**: each line is one possible message, with its own fields. For example `budget_alert` carries `category`, `percent` and `level`, while `expense_added`, `expense_updated` and `expense_deleted` carry an `expense_id`. A screen checks `message.type` and TypeScript then knows exactly which other fields exist.

**Who uses this file:** [`frontend/src/api/endpoints.ts`](03%20code%20walkthrough_11.md#98-frontendsrcapiendpointsts-one-function-per-backend-endpoint), [`frontend/src/auth/AuthContext.tsx`](03%20code%20walkthrough_11.md#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app), [`frontend/src/components/SplitEditor.tsx`](03%20code%20walkthrough_12.md#105-frontendsrccomponentsspliteditortsx-the-who-shares-this-expense-and-how-part-of-the-forms), [`frontend/src/hooks/useSocket.ts`](03%20code%20walkthrough_12.md#107-frontendsrchooksusesocketts-listen-on-a-websocket-and-reconnect-when-it-drops), [`frontend/src/lib/roles.ts`](03%20code%20walkthrough_12.md#110-frontendsrclibrolests-two-questions-about-a-role), [`frontend/src/pages/BalancesPage.tsx`](03%20code%20walkthrough_13.md#118-frontendsrcpagesbalancespagetsx-screen-7-balances-and-settling-up), [`frontend/src/pages/ExpenseFormPage.tsx`](03%20code%20walkthrough_13.md#117-frontendsrcpagesexpenseformpagetsx-screen-6-add-edit-or-open-one-expense), [`frontend/src/pages/MembersPage.tsx`](03%20code%20walkthrough_14.md#122-frontendsrcpagesmemberspagetsx-screen-11-members-invites-and-wallet-settings), [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), [`frontend/src/pages/RecurringPage.tsx`](03%20code%20walkthrough_13.md#120-frontendsrcpagesrecurringpagetsx-screen-9-recurring-bills), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs).

### Connecting back

[react doc 01 section 4](../../react/docs/01%20react%20and%20typescript%20basics.md#4-typescript-types) explained TypeScript types. Each type mirrors a pydantic schema from [part 3](03%20code%20walkthrough_3.md): for example `Wallet` mirrors `WalletOut` and `WalletCard` mirrors `WalletCard`, both in [`backend/app/schemas/wallets.py`](03%20code%20walkthrough_3.md#31-backendappschemaswalletspy-wallets-members-invites-and-categories). `Role` and `SplitType` list the same words as the Python enums in [`backend/app/domain/roles.py`](03%20code%20walkthrough_2.md#14-backendappdomainrolespy-the-three-roles) and [`backend/app/domain/splits.py`](03%20code%20walkthrough_2.md#15-backendappdomainsplitspy-splitting-an-expense-so-the-paise-add-up).

---

## Folder: `frontend/src/auth/` (3 files)

Who is logged in and the live notification count, shared with every screen through React contexts, and the guard in front of the logged-in screens.

**The files in this folder, in the order they are explained:**

- [`AuthContext.tsx`](#100-frontendsrcauthauthcontexttsx-who-is-logged-in-for-the-whole-app) — `AuthProvider` holds the logged-in user and the `login`/`logout` functions; `useAuth` lets any screen read them.
- [`BellContext.tsx`](#101-frontendsrcauthbellcontexttsx-the-live-notification-count-in-the-top-bar) — `BellProvider` keeps the unread count fresh by reloading it whenever a message arrives on the personal websocket `/ws/me`.
- [`RequireAuth.tsx`](#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen) — shows "Loading", sends a stranger to the login page and remembers where they were going, or lets the matching screen through.

## 100. `frontend/src/auth/AuthContext.tsx`: who is logged in, for the whole app

### Simple version

Many screens need to know who is logged in, and passing "the user" down through every layer by hand would be painful. A **context** is a shared value that any component below the provider can read directly. This file creates one for the login state and provides `useAuth()` to read it.

### Real-life example

A name badge on the building's lobby wall that anyone in the building can look at, instead of each person carrying a copy for each colleague.

### Real-world use case

Login state is the classic use of context. Everything else follows from it: the guard that sends strangers to the login page, the top bar that shows your name, and the 401 handling that logs you out.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
 2  
 3  import { clearToken, getToken, setToken, setUnauthorizedHandler } from "../api/client";
 4  import { api } from "../api/endpoints";
 5  import type { User } from "../api/types";
 6  
 7  interface AuthState {
 8    user: User | null;
 9    // true while we check a saved token at start-up
10    checking: boolean;
11    // true when the backend rejected our token, so the log-in page can say why you're there
12    expired: boolean;
13    login: (username: string, password: string) => Promise<void>;
14    logout: () => void;
15    setUser: (user: User) => void;
16  }
17  
18  // a context lets any component read the logged-in user without passing it down by hand (react doc 05 sections 1 and 2)
19  const AuthContext = createContext<AuthState | null>(null);
20  
21  // wraps the app and holds who is logged in (react doc 05 section 3)
22  export function AuthProvider({ children }: { children: ReactNode }) {
23    const [user, setUser] = useState<User | null>(null);
24    const [checking, setChecking] = useState(getToken() !== null);
25    const [expired, setExpired] = useState(false);
26  
27    useEffect(() => {
28      // a rejected token anywhere: forget it and the user; RequireAuth then sends you to log in (doc 1 section 17)
29      setUnauthorizedHandler(() => {
30        clearToken();
31        setUser(null);
32        setExpired(true);
33      });
34      // at start-up: if a token was saved, ask the backend who it belongs to
35      if (getToken() === null) return;
36      api.me().then(setUser).catch(() => undefined).finally(() => setChecking(false));
37    }, []);
38  
39    const login = async (username: string, password: string) => {
40      const { access_token } = await api.login(username, password);
41      setToken(access_token);
42      setUser(await api.me());
43      setExpired(false);
44    };
45  
46    const logout = () => {
47      clearToken();
48      setUser(null);
49      setExpired(false);
50    };
51  
52    return <AuthContext.Provider value={{ user, checking, expired, login, logout, setUser }}>{children}</AuthContext.Provider>;
53  }
54  
55  // the hook every component uses to read the auth state (react doc 05 section 4)
56  export function useAuth(): AuthState {
57    const state = useContext(AuthContext);
58    if (state === null) throw new Error("useAuth must be used inside <AuthProvider>");
59    return state;
60  }
```

**What each line does:**

- Line 1 — `createContext`, `useContext`, `useEffect` and `useState` from React, plus `ReactNode` (the type of "anything React can draw") written as `type ReactNode` because of `verbatimModuleSyntax`.
- Line 3 — the token helpers and `setUnauthorizedHandler` from `client.ts`.
- Line 4 — `api`, for the login and `me` calls.
- Line 5 — `User`, as a type only.
- Lines 7–8 — `AuthState`, the **shape of what the context holds**; `user` is a `User` or `null` when nobody is logged in.
- Lines 9–10 — `checking` is true while a saved token is being checked at start-up.
- Lines 11–12 — `expired` is true when the backend rejected our token, so the login page can say why you are there.
- Line 13 — `login(username, password)` returns a promise that resolves when the user is logged in.
- Line 14 — `logout()`.
- Line 15 — `setUser(user)`, so another screen (the profile page) can update the shown name.
- Line 16 — closes the type.
- Line 18 — a comment: a context lets any component read the user without passing it by hand.
- Line 19 — `createContext<AuthState | null>(null)` makes the context. `null` is the default, which only appears when a component is used **outside** the provider.
- Line 21 — a comment: the provider wraps the app and holds who is logged in.
- Line 22 — the `AuthProvider` component; `children` is whatever it wraps (the whole app).
- Line 23 — `user` starts as `null`.
- Line 24 — `checking` starts as `true` **if a token is already saved** (`getToken() !== null`), otherwise `false`. This is what stops a flash of the login page when you refresh the page while logged in.
- Line 25 — `expired` starts as `false`.
- Line 27 — `useEffect(() => {` runs code once the component has appeared on the screen.
- Line 28 — a comment: a rejected token anywhere means forget it and the user.
- Lines 29–33 — it registers the **unauthorised handler**: clear the saved token, clear the user and set `expired`. `request()` in `client.ts` calls this when a call with a token gets a 401. `RequireAuth` then notices `user` is `null` and redirects to the login page.
- Line 34 — a comment: at start-up, if a token was saved, ask the backend who it belongs to.
- Line 35 — if there is no token, stop here (nothing to check, and `checking` is already `false`).
- Line 36 — `api.me()` asks `GET /auth/me`. When it answers, `setUser` stores the user. `.catch(() => undefined)` ignores a failure (the handler above has already logged out on a 401). `.finally(() => setChecking(false))` ends the "checking" state either way.
- Line 37 — `}, []);`: the empty list means "run this effect **once**". In development, `StrictMode` runs it twice, so you may see two `/auth/me` calls; the production build makes one.
- Lines 39–44 — `login`: ask the backend for a token with the username and password (40), save it (41), ask `/auth/me` for the user and store it (42) and clear `expired` (43). If the password is wrong, `api.login` throws an `ApiError` and the lines after it never run; the login page catches that error and shows the message.
- Lines 46–50 — `logout`: delete the token, forget the user, clear `expired`.
- Line 52 — the provider hands the object `{ user, checking, expired, login, logout, setUser }` to everything inside it.
- Line 53 — closes the component.
- Line 55 — a comment: the hook every component uses.
- Lines 56–60 — `useAuth()` reads the context. If it is `null`, the component is outside the provider, which is a programming mistake, so it throws a clear message: `useAuth must be used inside <AuthProvider>`.

**Who uses this file:** [`frontend/src/auth/RequireAuth.tsx`](03%20code%20walkthrough_11.md#102-frontendsrcauthrequireauthtsx-the-guard-in-front-of-every-logged-in-screen), [`frontend/src/components/AppLayout.tsx`](03%20code%20walkthrough_12.md#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen), [`frontend/src/main.tsx`](03%20code%20walkthrough_11.md#94-frontendsrcmaintsx-where-the-frontend-starts), [`frontend/src/pages/LoginPage.tsx`](03%20code%20walkthrough_12.md#111-frontendsrcpagesloginpagetsx-screen-1-the-login-page), [`frontend/src/pages/ProfilePage.tsx`](03%20code%20walkthrough_14.md#125-frontendsrcpagesprofilepagetsx-screen-14-your-profile), [`frontend/src/pages/WalletLayout.tsx`](03%20code%20walkthrough_12.md#114-frontendsrcpageswalletlayouttsx-the-frame-around-one-wallet-loading-live-updates-and-the-tabs).

### Connecting back

[react doc 05 section 2](../../react/docs/05%20context%20and%20custom%20hooks.md#2-createcontext-and-usecontext), [react doc 05 section 3](../../react/docs/05%20context%20and%20custom%20hooks.md#3-a-provider-component) and [react doc 05 section 4](../../react/docs/05%20context%20and%20custom%20hooks.md#4-custom-hooks) built this pattern; [react doc 06 section 2](../../react/docs/06%20talking%20to%20the%20backend.md#2-keeping-the-token) built the token storage that it uses. Doc 1 [section 5](01%20app%20overview.md#5-signing-up-and-logging-in) is the screen. Doc 4 traces the login button through `login()` below.

---

## 101. `frontend/src/auth/BellContext.tsx`: the live notification count in the top bar

### Simple version

The top bar shows a red number: "3 unread". That number has to update **by itself** when somebody adds an expense, without you refreshing. This file loads the count, listens on your personal websocket, and reloads the count whenever anything arrives.

### Real-life example

A doorbell with a message counter. Each time the postman rings (a websocket message) the counter on the wall is re-read from the mailbox.

### Real-world use case

Live counters are a very visible feature. The pattern here, "a message only says *something changed*, then reload", is simple and cannot show a wrong number, because the number always comes from the backend.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { createContext, useContext, useState, type ReactNode } from "react";
 2  
 3  import { api } from "../api/endpoints";
 4  import { useLoad } from "../hooks/useLoad";
 5  import { useSocket } from "../hooks/useSocket";
 6  
 7  interface Bell {
 8    unread: number;
 9    // goes up by one for every live notification, so pages that show notifications or invites reload
10    version: number;
11    refresh: () => void;
12  }
13  
14  const BellContext = createContext<Bell | null>(null);
15  
16  // the notification count in the top bar, kept live through /ws/me (doc 1 section 15)
17  export function BellProvider({ children }: { children: ReactNode }) {
18    const [version, setVersion] = useState(0);
19    const { data, reload } = useLoad(() => api.notifications(), [version]);
20    useSocket("/ws/me", () => setVersion((v) => v + 1));
21    return (
22      <BellContext.Provider value={{ unread: data?.unread ?? 0, version, refresh: reload }}>{children}</BellContext.Provider>
23    );
24  }
25  
26  export function useBell(): Bell {
27    const bell = useContext(BellContext);
28    if (bell === null) throw new Error("useBell must be used inside <BellProvider>");
29    return bell;
30  }
```

**What each line does:**

- Line 1 — `createContext`, `useContext` and `useState` from React, and `ReactNode` as a type.
- Line 3 — `api`, for `api.notifications()`.
- Line 4 — `useLoad`, the hook that loads data from the backend.
- Line 5 — `useSocket`, the hook that listens on a websocket.
- Lines 7–8 — `Bell`, the shape of what the context holds; `unread` is the count.
- Lines 9–10 — `version`: a counter that goes up for every live message, so pages that show notifications or invites reload when it changes.
- Line 11 — `refresh`: a function that reloads the count at once (after marking notifications read).
- Line 12 — closes the type.
- Line 14 — the context, `null` by default.
- Line 16 — a comment: the notification count in the top bar, kept live through `/ws/me`.
- Line 17 — the `BellProvider` component.
- Line 18 — `version` starts at 0.
- Line 19 — `useLoad(() => api.notifications(), [version])` loads `GET /notifications` and **loads again whenever `version` changes**. It returns the `data` (the notifications and the `unread` count) and a `reload` function.
- Line 20 — `useSocket("/ws/me", () => setVersion((v) => v + 1))` opens the personal websocket; for **every message** it raises `version` by one. That change makes line 19 reload the count. The message itself is never read: it only means "something happened".
- Lines 21–23 — the provider gives out `unread` (`data?.unread ?? 0`, so 0 until the first load), the `version` and `refresh`.
- Line 24 — closes the component.
- Lines 26–30 — `useBell()`, the same pattern as `useAuth`: it throws a clear message if it is used outside `BellProvider`.

**Who uses this file:** [`frontend/src/components/AppLayout.tsx`](03%20code%20walkthrough_12.md#103-frontendsrccomponentsapplayouttsx-the-top-bar-and-the-frame-around-every-logged-in-screen), [`frontend/src/pages/NotificationsPage.tsx`](03%20code%20walkthrough_14.md#124-frontendsrcpagesnotificationspagetsx-screen-13-notifications), [`frontend/src/pages/WalletsPage.tsx`](03%20code%20walkthrough_12.md#113-frontendsrcpageswalletspagetsx-screen-3-my-wallets-my-invites-and-a-new-wallet-form).

### Connecting back

[react doc 05 section 3](../../react/docs/05%20context%20and%20custom%20hooks.md#3-a-provider-component) explained providers and [react doc 06 section 5](../../react/docs/06%20talking%20to%20the%20backend.md#5-websockets-in-the-browser) websockets in the browser. Doc 1 [section 15](01%20app%20overview.md#15-notifications) describes the bell, and the backend side is `/ws/me` in [`backend/app/api/ws.py`](03%20code%20walkthrough_8.md#69-backendappapiwspy-the-two-websocket-endpoints). `useLoad` and `useSocket` are explained with the hooks in this doc's next part.

---

## 102. `frontend/src/auth/RequireAuth.tsx`: the guard in front of every logged-in screen

### Simple version

Some screens must only be seen by logged-in people. This component stands in front of all of them like a bouncer: while the app is still checking the saved token it shows "Loading"; if nobody is logged in it sends the visitor to the login page; otherwise it lets the real screen through.

### Real-life example

A guard at a building's door. If you have a valid pass, you walk in. If not, you are sent to the reception desk with a note "this person was trying to reach the second floor", so after you sign in they can be sent straight there.

### Real-world use case

The same idea protects every real web app. Note the limit: this guard only protects the **screens**. The real protection is the backend, which checks the token on every request; a clever user can open any screen, but the backend will still answer 401.

### Technical deep dive

**The code** (the whole file, with line numbers):

```text
 1  import { Navigate, Outlet, useLocation } from "react-router-dom";
 2  
 3  import { useAuth } from "./AuthContext";
 4  
 5  // a guard around every logged-in page: no user means go to log in, remembering this page (react doc 04 section 6)
 6  export function RequireAuth() {
 7    const { user, checking, expired } = useAuth();
 8    const location = useLocation();
 9    if (checking) return <p className="page">Loading…</p>;
10    // the one place that redirects to log in, so "from" is always the page you were really on
11    if (user === null) return <Navigate to="/login" replace state={{ from: location.pathname, expired }} />;
12    // Outlet draws whichever child route matched (react doc 04 section 3)
13    return <Outlet />;
14  }
```

**What each line does:**

- Line 1 — `Navigate` (redirect), `Outlet` (the place where the matching child route is drawn) and `useLocation` (the current address).
- Line 3 — `useAuth`, to read the login state.
- Line 5 — a comment: a guard around every logged-in page.
- Line 6 — the `RequireAuth` component.
- Line 7 — it reads `user`, `checking` and `expired` from the auth context.
- Line 8 — `location` is the current address, such as `/wallets/1/balances`.
- Line 9 — while the saved token is still being checked, show a small "Loading…" text. It avoids a wrong flash of the login page.
- Line 10 — a comment: this is the one place that redirects to login, so `from` is always the page you were really on.
- Line 11 — if there is no user, redirect to `/login`. `replace` swaps the history entry (Back does not return to the guard). `state={{ from: location.pathname, expired }}` sends a small note along: where you were going and whether your login expired.
- Line 12 — a comment: `Outlet` draws whichever child route matched.
- Line 13 — otherwise, `<Outlet />`: the real screen appears.
- Line 14 — closes the component.

**Who uses this file:** [`frontend/src/App.tsx`](03%20code%20walkthrough_11.md#95-frontendsrcapptsx-which-address-shows-which-screen).

### Connecting back

[react doc 04 section 6](../../react/docs/04%20routing.md#6-protected-routes) explained protected routes, and [react doc 04 section 3](../../react/docs/04%20routing.md#3-nested-routes-and-outlet) the `Outlet`. `App.tsx` puts this component around all the logged-in routes (line 28). The login page reads the `from` and `expired` values it sends.

---
