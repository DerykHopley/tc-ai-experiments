// Builds output/report.html: the template with the data and d3 inlined, so the page needs no network.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs'

const here = new URL('.', import.meta.url).pathname
const d3 = readFileSync(`${here}node_modules/d3/dist/d3.min.js`, 'utf8')
const data = Object.fromEntries(
  readdirSync(`${here}data`).filter((f) => f.endsWith('.json')).map((f) => [f.slice(0, -5), JSON.parse(readFileSync(`${here}data/${f}`, 'utf8'))]),
)
const page = readFileSync(`${here}static/report-template.html`, 'utf8')
  .replace('__D3__', () => d3)
  .replace('__DATA__', () => JSON.stringify(data).replaceAll('</', '<\\/'))
writeFileSync(`${here}output/report.html`, page)
console.log(`output/report.html: ${Object.keys(data).join(', ')}, ${(page.length / 1024).toFixed(0)} KB`)
