// The install test's (#639) global teardown: uninstall what setup.ts installed and remove its throwaway folder; a failed uninstall fails the run
// (each test's world is removed by the journeys' own teardown). DOOR_INSTALL_KEEP=1 keeps the app to look at.
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, rmSync } from 'node:fs'
import { endRun } from '../journeys/teardown'
import { sweepCommand } from './close'
import { present, removeInstall } from './installer'
import type { Plan } from './installer'
import { STATE } from './setup'

/** Kills what runs from `folder`; nothing there (pkill's exit 1) or a failed kill is not the uninstall's business. */
function sweep(folder: string): void {
  const argv = sweepCommand(process.platform, folder)
  try {
    execFileSync(argv[0]!, argv.slice(1), { stdio: 'ignore', timeout: 60_000 })
  } catch {
    // nothing left running
  }
}

/** The processes whose program or command line names `folder`: the app's, or the uninstaller's temporary copy (`_?=folder`). */
function holders(folder: string): string {
  const f = folder.replace(/'/g, "''")
  try {
    return execFileSync('powershell', ['-NoProfile', '-Command',
      `Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*${f}*' -or $_.ExecutablePath -like '${f}*' } | ForEach-Object { "$($_.ProcessId) $($_.CommandLine)" }`],
    { encoding: 'utf8', timeout: 60_000 }).trim().replace(/\r?\n/g, ' | ')
  } catch {
    return ''
  }
}

export default function teardown(): void {
  endRun()
  if (!existsSync(STATE)) return
  const { plan, scratch } = JSON.parse(readFileSync(STATE, 'utf8')) as { plan: Plan | null; scratch?: string }
  if (!plan) return
  if (process.env.DOOR_INSTALL_KEEP === '1') {
    console.log(`\nKept the installed app: ${plan.executable}`)
    return
  }
  // whatever still runs from the install folder holds it on Windows (#111): a server the app's quit did not wait
  // for, Chromium under it, an app no test closed (a crashed worker, a timeout)
  if (plan.root) sweep(plan.root)
  removeInstall(plan, scratch, process.platform, {
    run: (argv) => void execFileSync(argv[0]!, argv.slice(1), { stdio: 'inherit' }),
    exists: present,
    holders,
    wait: (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms),
    rm: (path) => rmSync(path, { recursive: true, force: true, maxRetries: 3 }),
  })
}
