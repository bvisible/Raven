//// Neoffice — added file (no upstream equivalent): Raven's page never loads the desk's own stylesheet (desk.bundle.css). Its utility classes
//// (.flex, .grid, .relative…) stand outside any CSS layer and win over Raven's of the same name: on Frappe 16 a computer drew the page
//// unusable, on Frappe 15 a phone opened Raven on an empty page (22.12.2026).
import { readFileSync } from "node:fs"
import { fileURLToPath } from "node:url"
import { describe, expect, it } from "vitest"

const web = fileURLToPath(new URL("..", import.meta.url))
const PAGES = { "the source": `${web}index.html`, "the page served": `${web}../../raven/www/raven.html` }

describe("the stylesheets of Raven's page", () => {
    it.each(Object.entries(PAGES))("%s links the chrome's sheet and never the desk's", (_, path) => {
        const html = readFileSync(path, "utf8").replace(/<!--[\s\S]*?-->/g, "")
        const sheets = [...html.matchAll(/<link[^>]*rel="stylesheet"[^>]*?href="([^"]+)"/g)].map((match) => match[1])
        expect(sheets).toContain("{{ neoffice_theme_css_url }}")
        expect(sheets.filter((href) => /desk/i.test(href))).toEqual([])
    })
})
