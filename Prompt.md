# GitDeploy CMS — Project Integration Prompt

> **Instruction**: Give this entire prompt to any AI agent (e.g., VS Code Copilot, Cursor, Claude, GPT) along with your project's codebase. The AI will make all necessary changes to make your project fully compatible with the GitDeploy CMS desktop application.

---

## Context: What is GitDeploy CMS?

GitDeploy CMS is a desktop application (Python/PySide6) that acts as a visual, no-code content editor for web projects hosted on GitHub. It reads a `schema.json` file from the repository to understand the project's data structure, then presents a dynamic GUI for editing that data. Changes are committed back to GitHub via the GitHub API.

**The CMS does NOT touch your project's source code, styling, or logic.** It only reads and writes specific JSON data files. Your project's frontend code is responsible for reading those JSON files and rendering the content.

---

## Your Task: Make This Project CMS-Compatible

Analyze the current project thoroughly (all files, components, and content), then perform **all** of the following steps:

---

### STEP 1 — Identify User-Editable Content (Constants/Config)

Do **NOT** scan every file and convert every inch of the website into JSON. Complex logic, internal states, and structural data are for the developer and must remain untouched. 

Focus **ONLY** on the specific data designated for the user to modify (this is usually found isolated in a `Constants` file, config files, or similar content structures). Identify these user-editable pieces, which typically include:

- Site title, tagline, descriptions, meta tags
- Navigation links and labels
- Section headings, body text, paragraphs
- Button labels and call-to-action text
- Image paths and alt text
- Lists of items (blog posts, features, team members, products, testimonials, FAQs, etc.)
- Basic boolean flags (e.g., `show_banner`, `is_active`)
- Simple numeric values (e.g., `items_per_page`)

---

### STEP 2 — Design the JSON Data Files

Group the identified content into **logical collections**. Apply these rules:

- **Use `type: "object"`** for a single set of key-value settings (e.g., site-wide settings, hero section, footer).
- **Use `type: "array"`** for lists of repeating items (e.g., blog posts, team members, nav links).
- Each collection maps to **one JSON file** stored in the `data/` directory (e.g., `data/settings.json`, `data/posts.json`).
- Array items **must** include a unique `id` field (string UUID or sequential string).
- Image fields should store a **public URL path** that reflects the collection type and item id (e.g., `/assets/projects/ai-agent/cover.png`, `/assets/games/level-devil/screenshot.jpg`), not a local filesystem path.

**Path structure for images (3 levels deep):**
```
<media-folder>/<collection-type>/<item-id>/<filename>
```
- `<media-folder>`: the actual static assets folder of the project (`assets`, `uploads`, `images`, etc.)
- `<collection-type>`: named after what the collection represents — e.g., `projects`, `games`, `products`, `team`, `posts`, `items` — **not** a hardcoded word like "my-project"
- `<item-id>`: the unique `id` of the specific item (the CMS creates this subfolder automatically)
- `<filename>`: the image file name

**Example file structure:**
```
data/
  projects.json    ← [ { "id": "ai-agent",    "image": "/assets/projects/ai-agent/cover.png" }, ... ]
  games.json       ← [ { "id": "level-devil", "image": "/assets/games/level-devil/cover.png" }, ... ]
  team.json        ← [ { "id": "hatim",       "avatar": "/assets/team/hatim/photo.jpg" },       ... ]
public/            ← (or "static/", "dist/", etc. — whatever this project uses)
  assets/          ← (or "uploads/", "images/" — match the project's actual folder name)
    projects/      ← one subfolder per collection type
      ai-agent/    ← one subfolder per item id (created automatically by the CMS)
        cover.png
    games/
      level-devil/
        cover.png
    team/
      hatim/
        photo.jpg
```

---

### STEP 3 — Create the Schema File

Create the file `.gitcms/schema.json` in the **project root**. This file tells the CMS what fields exist and how to render them.

**Full Schema Specification:**

```json
{
  "uploads_path": "public/assets/projects",
  "collections": [
    {
      "name": "Human-readable collection name shown in CMS tab",
      "file": "data/filename.json",
      "type": "object",
      "fields": [
        { "name": "field_key", "type": "string",  "label": "Label in CMS", "required": true },
        { "name": "field_key", "type": "text",    "label": "Label in CMS", "rows": 4 },
        { "name": "field_key", "type": "number",  "label": "Label in CMS", "min": 0, "max": 100 },
        { "name": "field_key", "type": "boolean", "label": "Label in CMS" },
        { "name": "field_key", "type": "image",   "label": "Label in CMS" },
        { "name": "field_key", "type": "image_array", "label": "Label in CMS" }
      ]
    },
    {
      "name": "Human-readable collection name shown in CMS tab",
      "file": "data/items.json",
      "type": "array",
      "id_field": "id",
      "fields": [
        { "name": "id",    "type": "string", "label": "ID",    "required": true },
        { "name": "title", "type": "string", "label": "Title", "required": true },
        { "name": "body",  "type": "text",   "label": "Body",  "rows": 5 },
        { "name": "image", "type": "image",  "label": "Cover Image" },
        { "name": "screenshots", "type": "image_array", "label": "Screenshots" }
      ]
    }
  ]
}
```

**Field type reference:**

| Type          | CMS Widget              | JSON value type        | Notes                                      |
|---------------|-------------------------|------------------------|--------------------------------------------|
| `string`      | Single-line text input  | `string`               | Short text, titles, URLs, slugs            |
| `text`        | Multi-line textarea     | `string`               | Paragraphs, bios, descriptions. Use `rows` |
| `number`      | Numeric spinner         | `number`               | Use `min` / `max` for bounds               |
| `boolean`     | Checkbox                | `boolean`              | Toggles and flags                          |
| `image`       | File picker + upload    | `string` (URL path)    | Single image file upload                   |
| `image_array` | Multi-file list         | `array` of strings     | Multiple images (e.g., screenshots gallery)|

**Schema validation rules (must follow exactly):**
- `name` (field): must be a valid JSON key, snake_case preferred, no spaces.
- `type` (collection): must be exactly `"object"` or `"array"`.
- `type` (field): must be one of `"string"`, `"text"`, `"number"`, `"boolean"`, `"image"`, `"image_array"`.
- `id_field`: required for `array` type. Specifies which field is the unique identifier (default `"id"`).
- `file`: relative path from the repo root, using forward slashes.
- `uploads_path`: relative path **to the collection's media folder** — two levels deep:
  1. The project's actual static-assets root (`assets/`, `uploads/`, `images/`, `static/`, etc.) — inspect the existing `public/` directory and use whatever name is already there, never invent one.
  2. A subfolder named after **what the collection represents** (`projects`, `games`, `products`, `team`, `posts`, `items`, etc.) — derive this from the collection's semantic meaning, not a generic placeholder.

  Full format: `"public/<media-folder>/<collection-type>"` (e.g., `"public/assets/projects"`, `"public/uploads/games"`, `"public/assets/team"`).

- `path_strategy` *(per image/image_array field, optional)*: controls where each field's file is stored inside the repo. Choose based on the project's actual existing structure:

  | Value | File location | When to use |
  |---|---|---|
  | `"per_item"` *(default)* | `{uploads_path}/{item-id}/{filename}` | Each item has its own isolated folder (most projects) |
  | `"flat"` | `{uploads_path}/{filename}` | All files of this type share one folder regardless of item (e.g. a shared `assets/images/` for all covers) |
  | `"custom"` | `{upload_path}/{filename}` | Field has a fully independent path different from the collection's `uploads_path` (e.g. videos in `assets/videos/`, images in `assets/images/`) |

  When using `"custom"`, you **must** also specify `"upload_path"` on the same field:
  ```json
  { "name": "video", "type": "image", "path_strategy": "custom", "upload_path": "public/assets/videos" }
  ```

  **Rule:** inspect the project's existing folder structure and match it exactly. Never invent a structure that does not exist.

- `subfolder` *(per image/image_array field, optional)*: appends an extra subfolder **inside** the resolved path. Works with any `path_strategy`. Use when a project organises different asset types in named subfolders within the item directory:
  ```json
  { "name": "screenshots", "type": "image_array", "subfolder": "screenshots" }
  // result: public/assets/games/{id}/screenshots/1.png

  { "name": "videos", "type": "image_array", "subfolder": "videos" }
  // result: public/assets/games/{id}/videos/1.mp4
  ```

---

### STEP 4 — Create the Initial Data Files

For each collection defined in the schema, create the corresponding JSON file populated with the **current user-editable content** extracted from the `Constants` or designated config files.

- `object` files must be a single JSON object `{ }`.
- `array` files must be a JSON array `[ ]` of objects.
- Every array item must have a unique `id` string field.
- All existing user-editable content must be preserved accurately — do not invent or omit data.

---

### STEP 5 — Refactor the Frontend to Read Data Dynamically

Update the frontend code so it **reads content from the JSON data files** instead of using hardcoded values. The implementation depends on the project's framework:

#### For React / Next.js / Vue / Svelte (component-based):
- In each component or page that uses hardcoded content, import or fetch the corresponding JSON file.
- Use the fetched data to populate props, state, or template variables.
- For static site generators (Next.js, Gatsby, Astro), read JSON files at build time using `fs.readFileSync` or equivalent in `getStaticProps` / data loaders.
- For client-side React/Vue/Svelte apps, fetch JSON at runtime using `fetch('/data/settings.json')` in `useEffect` / `onMounted` / lifecycle hooks.

#### For plain HTML + JavaScript:
- Use `fetch('data/settings.json')` inside `DOMContentLoaded`.
- Must be served via a local HTTP server (not `file://`) for `fetch` to work.

#### For PHP:
- Use `file_get_contents('data/settings.json')` and `json_decode(...)`.

#### For any framework:
- **Remove the migrated content** from the `Constants` or source files after extracting them to JSON. Do NOT touch complex logic strings.
- Ensure image `src` attributes are populated from the JSON image path fields.
- Handle loading states gracefully if fetching is asynchronous.

---

### STEP 6 — Final Checklist (Verify Before Done)

Before finishing, confirm all of the following:

- [ ] `.gitcms/schema.json` exists at the project root and is valid JSON.
- [ ] Every field `type` in the schema is one of the 5 allowed values.
- [ ] Every `array` collection has `"id_field"` defined and every item has that field populated with a unique string.
- [ ] Every collection's `"file"` path matches an actually existing JSON data file.
- [ ] All JSON data files contain the real content (not placeholders or empty values).
- [ ] No hardcoded content strings remain in the source code for fields that are now in the schema.
- [ ] The frontend correctly reads from JSON and renders the content (test it).
- [ ] Image fields in JSON store a valid public URL path following the 3-level structure: `/<media-folder>/<collection-type>/<item-id>/filename` (e.g., `/assets/projects/ai-agent/cover.png`, `/assets/games/level-devil/screenshot.jpg`).
- [ ] The `uploads_path` in the schema uses the **actual media folder name** already present in the project (`assets/`, `uploads/`, `images/`, etc.) — never a hardcoded default.
- [ ] The `uploads_path` subfolder is named after **what the collection represents** (`projects`, `games`, `products`, `team`, etc.) — not a generic placeholder.
- [ ] The `uploads_path` directory exists in the project (create it if it doesn't exist).
- [ ] Every `image` / `image_array` field has the correct `path_strategy` that matches how the project actually organises its static files (`per_item`, `flat`, or `custom`).
- [ ] All data files use UTF-8 encoding with proper Unicode support for international text.

---

## Important Notes

- **Do not modify** any build configs, package.json scripts, CI/CD files, or deployment settings.
- **Do not rename** existing routes, pages, or component files (only modify their internals).
- **Preserve all existing functionality** — the site must work exactly as before, just with data sourced from JSON files.
- The `.gitcms/` directory should be committed to the repository so the CMS can read the schema from GitHub.
- The `data/` directory and all JSON files should also be committed to the repository.
- The media folder structure follows 3 levels: `public/<media-folder>/<collection-type>/<item-id>/`. The `<media-folder>` must match what already exists in the project. The `<collection-type>` must reflect what the collection represents. The `<item-id>` subfolder is created automatically by the CMS per item. **Never dump all files into the root media folder.**
- **Smart Garbage Collector (GC):** You do NOT need to manually delete or manage old orphaned image files. The CMS features a Smart GC that runs during commit. It safely deletes any image file that exists in the upload folders but is no longer referenced anywhere in the JSON data.
