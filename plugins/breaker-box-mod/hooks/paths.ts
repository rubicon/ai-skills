import type { Scope } from './scopes'

// Claude Code's config directory: CLAUDE_CONFIG_DIR when set and non-empty, else <HOME>/.claude.
export async function configBase($: any): Promise<string> {
  const override: string | undefined = await $.env.get('CLAUDE_CONFIG_DIR')
  if (override) return override
  const home: string | undefined = await $.env.get('HOME')
  if (!home) throw new Error('HOME is not set')
  return `${home}/.claude`
}

// The local file sits at the git repository root, except outside git or when that root is the home directory.
async function localBase($: any, root: string): Promise<string> {
  try {
    const result = await $.process.run(['git', 'rev-parse', '--show-toplevel'], { cwd: root })
    const top = typeof result?.stdout === 'string' ? result.stdout.trim() : ''
    if (result?.exitCode === 0 && top !== '' && top !== (await $.env.get('HOME'))) return top
  } catch {
    // git is missing or could not run; the project root stands
  }
  return root
}

export async function settingsPath($: any, scope: Scope): Promise<string> {
  if (scope === 'user') return `${await configBase($)}/settings.json`
  const root: string = await $.session.root()
  if (scope === 'project') return `${root}/.claude/settings.json`
  return `${await localBase($, root)}/.claude/settings.local.json`
}
