import { join, resolve } from 'node:path'
import { homedir } from 'node:os'
import { fileURLToPath } from 'node:url'
import { apply as registerFilesystem } from '@deepseek-ai/dsh-skill-filesystem'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'readable-verilog-suite'
export const inject = ['skills', 'tools', 'workingDirectory']

export function apply(ctx) {
  registerFilesystem(ctx, {
    providerName: name,
    bundledSkillDir: fileURLToPath(new URL('./skills/', import.meta.url)),
    includeDefaultRoots: false,
    watch: false,
  })

  ctx.tools.register(defineTool({
    name: 'verilog_runtime',
    description: 'Locate the active Readable Verilog skill and its Python entry for this workspace. Call once for a new RTL workflow if the runtime is unknown, then run dispatch using the normal shell tool.',
    parameters: {},
    output: {
      schema: { type: 'string' },
      render: (_args, value) => [{ type: 'text', text: value }],
    },
    async execute(_args, exec) {
      if (!exec.agent) throw new Error('verilog_runtime requires an agent session')
      const cwd = await ctx.workingDirectory.ensure(exec.agent, exec.signal)
      const skills = await ctx.skills.list({ cwd, scope: exec.agent, signal: exec.signal })
      const main = skills.find(skill => skill.name === 'readable-verilog-generator')
      if (!main?.invocation.modelInvocable || main.resourceBase?.kind !== 'directory') {
        throw new Error('The main Verilog skill is disabled, unavailable, or has no filesystem root.')
      }
      const root = main.resourceBase.path
      const configured = process.env.READABLE_VERILOG_ENV
      const env = configured
        ? resolve(cwd, configured.replace(/^~(?=$|[\\/])/, () => homedir()))
        : join(root, '.venv')
      const python = process.platform === 'win32' ? join(env, 'Scripts', 'python.exe') : join(env, 'bin', 'python')
      return JSON.stringify({
        workspace: cwd,
        provider: main.provider,
        skill_directory: root,
        python_candidate: python,
        runtime_lookup: ['python', '-B', join(root, 'scripts', 'setup_environment.py'), '--check'],
        first_dispatch: [python, '-B', '-m', 'verilog_generator', 'dispatch', '--work-dir', cwd, '--goal', '<deliverable and acceptance criteria>'],
        troubleshooting: ['python', '-B', join(root, 'scripts', 'check_environment.py')],
      })
    },
  }))
}
