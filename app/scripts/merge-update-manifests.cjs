// One latest.yml for both Windows installers (#17). electron-updater reads latest.yml on Windows whatever the
// architecture and picks, among its `files`, the .exe whose name has process.arch in it (`arm64` for the ARM build),
// else the first. The x64 and the ARM installers are built on different runners, each with a manifest of its own;
// this lists the x64 one first (what any other machine takes) and the ARM one after it.
//   node merge-update-manifests.cjs latest.yml latest-windows-arm64.yml > merged.yml
const { readFileSync } = require('node:fs')

/** A manifest's lines, where its `files:` list ends, that list's entries and the manifest's version. */
function parts(text) {
  const lines = text.split('\n')
  const start = lines.indexOf('files:')
  if (start < 0) throw new Error('no files: list in the manifest')
  let end = start + 1
  while (end < lines.length && /^\s/.test(lines[end])) end++
  const version = /^version: (.+)$/m.exec(text)?.[1]
  return { lines, end, version, files: lines.slice(start + 1, end) }
}

function mergeManifests(x64, arm64) {
  const a = parts(x64)
  const b = parts(arm64)
  if (a.version !== b.version) throw new Error(`the manifests are of different versions: ${a.version}, ${b.version}`)
  return [...a.lines.slice(0, a.end), ...b.files, ...a.lines.slice(a.end)].join('\n')
}

exports.mergeManifests = mergeManifests

if (require.main === module) {
  const [x64, arm64] = process.argv.slice(2)
  process.stdout.write(mergeManifests(readFileSync(x64, 'utf8'), readFileSync(arm64, 'utf8')))
}
