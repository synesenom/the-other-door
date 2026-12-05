// The install test's (#639) pure part: which installer to take, how a user installs it on each system, where
// the installed app's executable and resources end up, how it is removed, and where its data folder is.
// No process is started here; install.e2e.ts runs the plan.
import { closeSync, lstatSync, openSync, readdirSync, readSync } from 'node:fs'
import { join, posix, win32 } from 'node:path'

export type Kind = 'dmg' | 'exe' | 'appimage' | 'deb'

/** The installer kinds a system takes, the user's first choice first. */
export function kindsFor(platform: string): Kind[] {
  if (platform === 'darwin') return ['dmg']
  if (platform === 'win32') return ['exe']
  return ['appimage', 'deb']
}

export function kindOf(file: string): Kind | null {
  const lower = file.toLowerCase()
  if (lower.endsWith('.dmg')) return 'dmg'
  if (lower.endsWith('.exe')) return 'exe'
  if (lower.endsWith('.appimage')) return 'appimage'
  if (lower.endsWith('.deb')) return 'deb'
  return null
}

const versionOf = (file: string): number[] => (/-(\d+)\.(\d+)\.(\d+)-/.exec(file) ?? []).slice(1).map(Number)

function newer(a: number[], b: number[]): number {
  for (let i = 0; i < 3; i++) if ((a[i] ?? 0) !== (b[i] ?? 0)) return (b[i] ?? 0) - (a[i] ?? 0)
  return 0
}

/**
 * The installer to test among the files of `dist/` (the release's names: `the-other-door-<v>-mac-<arch>.dmg`,
 * `the-other-door-<v>-linux-amd64.deb`, and for Windows and the AppImage, which carry no architecture,
 * `The-other-door-<v>-Windows.exe` (x64) and `The-other-door-<v>-Windows-arm64.exe`, `The-other-door-<v>-Linux.AppImage`;
 * #17): this system's, this architecture's (Windows on ARM takes the ARM build, else the x64 one, which runs
 * emulated; the AppImage is x64 only),
 * the newest version. `kind` picks between a system's kinds (Linux: AppImage, else `.deb`).
 */
export function pickInstaller(files: string[], platform: string, arch: string, kind?: Kind): string | null {
  const kinds = kind ? [kind] : kindsFor(platform)
  const os = platform === 'darwin' ? 'mac' : platform === 'win32' ? 'windows' : 'linux'
  const builds = platform === 'linux' && arch === 'x64' ? ['x64', 'amd64'] : [arch]
  for (const k of kinds) {
    const found = files
      .filter((f) => {
        const lower = f.toLowerCase()
        if (kindOf(f) !== k || !lower.includes(`-${os}`)) return false
        if (k === 'exe') return lower.includes(`-${os}.`) || lower.includes(`-${os}-x64.`) || (arch === 'arm64' && lower.includes(`-${os}-arm64.`))
        if (k === 'appimage') return arch === 'x64' && (lower.includes(`-${os}.`) || builds.some((b) => lower.includes(`-${os}-${b}.`)))
        return builds.some((b) => f.includes(`-${os}-${b}.`))
      })
      .sort((a, b) => newer(versionOf(a), versionOf(b)) || Number(b.includes(`-${arch}.`)) - Number(a.includes(`-${arch}.`)))
    if (found[0]) return found[0]
  }
  return null
}

export interface Plan {
  kind: Kind
  /** The commands that install it, in order. */
  install: string[][]
  /** The installed app's executable (for an AppImage, the AppImage itself). */
  executable: string
  /** The commands that remove it again (after which `root` is deleted). */
  uninstall: string[][]
  /** The throwaway folder it goes into; `null` for the `.deb`, which apt installs system-wide. */
  root: string | null
}

const APP_NAME = 'The other door'
const EXE_NAME = 'the-other-door'
/** The `.deb`'s package name: package.json's `name`. */
export const DEB_PACKAGE = 'door-app'

/** How a user installs `installer`, into the throwaway folder `root` where the system allows it. */
export function installPlan(installer: string, platform: string, root: string): Plan {
  const kind = kindOf(installer)
  if (!kind) throw new Error(`not an installer: ${installer}`)
  const p = platform === 'win32' ? win32 : posix
  switch (kind) {
    case 'dmg': {
      // open the .dmg and drag the app into a folder: here a throwaway one instead of /Applications
      const mount = p.join(root, 'volume')
      const app = p.join(root, `${APP_NAME}.app`)
      return {
        kind,
        install: [
          ['hdiutil', 'attach', '-nobrowse', '-readonly', '-noautoopen', '-mountpoint', mount, installer],
          ['ditto', p.join(mount, `${APP_NAME}.app`), app],
          // forced: diskimages-helper or Spotlight can still hold the read-only volume ("Resource busy")
          ['hdiutil', 'detach', '-force', mount],
        ],
        executable: p.join(app, 'Contents', 'MacOS', APP_NAME),
        uninstall: [],
        root,
      }
    }
    case 'exe': {
      // the NSIS installer, silently, for this user only; /D= must come last and unquoted
      const dir = p.join(root, 'app')
      return {
        kind,
        install: [[installer, '/S', `/D=${dir}`]],
        executable: p.join(dir, `${EXE_NAME}.exe`),
        uninstall: [[p.join(dir, `Uninstall ${EXE_NAME}.exe`), '/S']],
        root,
      }
    }
    case 'appimage': {
      const target = p.join(root, p.basename(installer))
      return { kind, install: [['cp', installer, target], ['chmod', '+x', target]], executable: target, uninstall: [], root }
    }
    case 'deb':
      // apt wants a path, not a bare name; it installs into /opt for every user (sudo asks once)
      return {
        kind,
        install: [['sudo', 'apt-get', 'install', '-y', posix.isAbsolute(installer) ? installer : `./${installer}`]],
        executable: posix.join('/opt', APP_NAME, EXE_NAME),
        uninstall: [['sudo', 'apt-get', 'remove', '-y', DEB_PACKAGE]],
        root: null,
      }
  }
}

/** The installed app's resources (the bundle: python/, door/, bin/) next to its executable; an AppImage's only at run time. */
export function resourcesOf(executable: string, platform: string): string | null {
  if (kindOf(executable) === 'appimage') return null
  const p = platform === 'win32' ? win32 : posix
  return platform === 'darwin' ? p.resolve(p.dirname(executable), '..', 'Resources') : p.join(p.dirname(executable), 'resources')
}

/** The bundled Python inside `resources`, as the packaged app starts it (src/main/door-server.ts). */
export function bundledPython(resources: string, platform: string): string {
  return platform === 'win32' ? win32.join(resources, 'python', 'python.exe') : posix.join(resources, 'python', 'bin', 'python3')
}

/** Where the data folder is when nothing overrides it, as docs/manual-app.md says ("Your data"). */
export function documentedDataFolder(platform: string, home: string, appData?: string): string {
  if (platform === 'darwin') return posix.join(home, 'Library', 'Application Support', APP_NAME)
  if (platform === 'win32') return win32.join(appData ?? win32.join(home, 'AppData', 'Roaming'), APP_NAME)
  return posix.join(home, '.config', APP_NAME)
}

/**
 * `base` with `over` laid on top, a key of `over` replacing `base`'s whatever its case (Windows' `Path` and
 * the world's `PATH` are one variable: both in one environment would leave the child to pick).
 */
export function layEnv(base: Record<string, string | undefined>, over: Record<string, string>): Record<string, string> {
  const replaced = new Set(Object.keys(over).map((k) => k.toUpperCase()))
  const out: Record<string, string> = {}
  for (const [k, v] of Object.entries(base)) if (v !== undefined && !replaced.has(k.toUpperCase())) out[k] = v
  return { ...out, ...over }
}

/** The ERROR lines of a problem log (`<UTC time> <LEVEL> <where>: <message>`, core/problem_log.py and main/problem-log.ts). */
export function errorLines(log: string): string[] {
  return log.split(/\r?\n/).filter((l) => /^\S+ ERROR /.test(l))
}

/** The commands that show the signature a user meets (reported, not judged while the builds are unsigned). */
export function signingCommands(platform: string, executable: string): string[][] {
  if (platform === 'darwin') {
    const app = posix.resolve(posix.dirname(executable), '..', '..')
    return [
      ['codesign', '--display', '--verbose=2', app],
      ['spctl', '--assess', '--type', 'execute', '--verbose=2', app],
    ]
  }
  if (platform === 'win32') {
    const quoted = executable.replace(/'/g, "''")
    return [['powershell', '-NoProfile', '-Command', `Get-AuthenticodeSignature '${quoted}' | Format-List Status,StatusMessage,SignerCertificate`]]
  }
  return []
}

/** One command the macOS build must pass: its exit status, and for `mustMatch` the text it prints (codesign -dv writes to stderr). */
export type SigningCheck = { argv: string[]; mustMatch?: RegExp }

/**
 * What the bundled Chromium's Mach-O files must pass on macOS (#176): a valid signature each (`--strict`, so
 * a file macOS would refuse to run fails here and not on the user's first Prepare) and, in a Developer ID
 * build (`doorSigned`), the hardened runtime flag.
 */
export function chromiumSigningChecks(machOs: string[], doorSigned: boolean): SigningCheck[] {
  return machOs.flatMap((file) => [
    { argv: ['codesign', '--verify', '--strict', file] },
    ...(doorSigned ? [{ argv: ['codesign', '-dv', file], mustMatch: /flags=0x[0-9a-f]+\([^)]*\bruntime\b/ }] : []),
  ])
}

/** The Mach-O files of a folder, whole tree, told by their first four bytes; links are not followed. */
export function machOFiles(dir: string): string[] {
  const out: string[] = []
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name)
    if (entry.isDirectory()) out.push(...machOFiles(path))
    else if (entry.isFile() && MACH_O.has(head(path))) out.push(path)
  }
  return out.sort()
}

function head(path: string): string {
  const fd = openSync(path, 'r')
  try {
    const bytes = Buffer.alloc(4)
    return readSync(fd, bytes, 0, 4, 0) === 4 ? bytes.toString('hex') : ''
  } finally {
    closeSync(fd)
  }
}

/** The first four bytes of a Mach-O file, thin (32 and 64 bit, either byte order) or universal. */
const MACH_O = new Set(['feedface', 'feedfacf', 'cefaedfe', 'cffaedfe', 'cafebabe', 'bebafeca'])

/** Whether `path` is there, a dangling link included (`existsSync` follows links, so it misses one). */
export function present(path: string): boolean {
  try {
    lstatSync(path)
    return true
  } catch {
    return false
  }
}

export interface UninstallIo {
  run: (argv: string[]) => void
  exists: (path: string) => boolean
  wait: (ms: number) => void
  /** What still runs from or on the install folder, for the message when it is left behind (Windows). */
  holders?: (dir: string) => string
}

/** How long the Windows uninstaller gets to remove the install folder: emulated NSIS on ARM took 5 minutes to install. */
const UNINSTALL_WAIT_S = 300

/**
 * Run the plan's uninstall commands and return what went wrong (empty = clean). On Windows the NSIS uninstaller
 * hands over to a temporary copy and returns at once, so the install folder (which it must remove) is polled for
 * up to 5 minutes before it counts as left behind. That folder is `root\app`, the installer's `/D=`, not `root`
 * itself: `root` is the test's own throwaway folder, which the uninstaller never touches and teardown removes.
 * The .deb's folder under /opt, /usr/bin link and launcher are checked after `apt-get remove`, which returns only
 * when it is done.
 */
export function uninstallFailures(plan: Plan, platform: string, io: UninstallIo): string[] {
  const failures: string[] = []
  for (const argv of plan.uninstall) {
    try {
      io.run(argv)
    } catch (e) {
      failures.push(`could not uninstall: ${argv.join(' ')}: ${e instanceof Error ? e.message : e}`)
    }
  }
  if (platform === 'win32' && plan.root) {
    const dir = win32.dirname(plan.executable)
    for (let i = 0; i < UNINSTALL_WAIT_S && io.exists(dir); i++) io.wait(1000)
    if (io.exists(dir)) {
      const running = io.holders?.(dir)
      failures.push(`the uninstaller left ${dir} behind${running ? `; still running: ${running}` : ''}`)
    }
  }
  // the .deb: apt-get remove is synchronous, so what the package put on the system is checked once (#117): its
  // folder under /opt, the /usr/bin link its postinst made (update-alternatives or ln) and its postrm removes, and
  // the launcher (electron-builder's templates/linux/after-install.tpl, after-remove.tpl; FpmTarget's .desktop)
  if (plan.kind === 'deb') {
    for (const left of [posix.dirname(plan.executable), `/usr/bin/${EXE_NAME}`, `/usr/share/applications/${EXE_NAME}.desktop`]) {
      if (io.exists(left)) failures.push(`the uninstaller left ${left} behind`)
    }
  }
  return failures
}

/**
 * The install test's teardown after the app was installed: uninstall it, remove the throwaway folder `scratch` even
 * when the uninstall failed, and throw when anything went wrong, which fails the Playwright run (#114).
 */
export function removeInstall(
  plan: Plan,
  scratch: string | undefined,
  platform: string,
  io: UninstallIo & { rm: (path: string) => void },
): void {
  const failures = uninstallFailures(plan, platform, io)
  if (scratch) {
    try {
      io.rm(scratch)
    } catch (e) {
      failures.push(`could not remove ${scratch}: ${e instanceof Error ? e.message : e}`)
    }
  }
  if (failures.length) throw new Error(`The uninstall failed:\n${failures.join('\n')}`)
}
