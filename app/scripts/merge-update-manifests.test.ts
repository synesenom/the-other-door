import { createRequire } from 'node:module'
import { describe, expect, it } from 'vitest'

const { mergeManifests } = createRequire(import.meta.url)('./merge-update-manifests.cjs') as {
  mergeManifests: (x64: string, arm64: string) => string
}

const x64 = `version: 0.6.0
files:
  - url: The-other-door-0.6.0-Windows.exe
    sha512: AAA==
    size: 100
path: The-other-door-0.6.0-Windows.exe
sha512: AAA==
releaseDate: '2026-12-01T10:00:00.000Z'
`
const arm64 = `version: 0.6.0
files:
  - url: The-other-door-0.6.0-Windows-arm64.exe
    sha512: BBB==
    size: 90
path: The-other-door-0.6.0-Windows-arm64.exe
sha512: BBB==
releaseDate: '2026-12-01T10:05:00.000Z'
`

describe('mergeManifests', () => {
  it('lists the x64 installer first and the ARM one after it, keeping the x64 manifest otherwise', () => {
    expect(mergeManifests(x64, arm64)).toBe(`version: 0.6.0
files:
  - url: The-other-door-0.6.0-Windows.exe
    sha512: AAA==
    size: 100
  - url: The-other-door-0.6.0-Windows-arm64.exe
    sha512: BBB==
    size: 90
path: The-other-door-0.6.0-Windows.exe
sha512: AAA==
releaseDate: '2026-12-01T10:00:00.000Z'
`)
  })

  it('refuses manifests of two versions', () => {
    expect(() => mergeManifests(x64, arm64.replace('version: 0.6.0', 'version: 0.6.1'))).toThrow(/version/)
  })
})
