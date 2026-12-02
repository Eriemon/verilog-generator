import { join, resolve } from 'node:path'
import { lstat, readFile, realpath, rename, stat, unlink, writeFile } from 'node:fs/promises'
import { createHash, randomUUID } from 'node:crypto'
import { homedir } from 'node:os'
import { fileURLToPath } from 'node:url'
import { apply as registerFilesystem } from '@deepseek-ai/dsh-skill-filesystem'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'readable-verilog-suite'
export const inject = ['skills', 'tools', 'workingDirectory', 'userQuestions']

async function readRecord(folder, name) {
  const path = join(folder, name)
  if (!(await lstat(path)).isFile()) throw new Error(`Expected a regular workflow file: ${name}`)
  return JSON.parse(await readFile(path, 'utf8'))
}

export function apply(ctx) {
  registerFilesystem(ctx, {
    providerName: name,
    bundledSkillDir: fileURLToPath(new URL('./skills/', import.meta.url)),
    includeDefaultRoots: false,
    watch: false,
  })

  ctx.tools.register(defineTool({
    name: 'verilog_runtime',
    description: 'Locate the active RTL skill once. From workspace run first_dispatch when available, otherwise run runtime_lookup to locate or diagnose the environment.',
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
      let interpreterStatus
      try {
        interpreterStatus = (await stat(python)).isFile() ? 'present' : 'not_file'
      } catch (error) {
        if (!['ENOENT', 'ENOTDIR', 'EACCES', 'EPERM'].includes(error.code)) throw error
        interpreterStatus = ['ENOENT', 'ENOTDIR'].includes(error.code) ? 'missing' : 'inaccessible'
      }
      const setup = ['python', '-B', join(root, 'scripts', 'setup_environment.py')]
      const dispatchArgs = ['-B', '-m', 'verilog_generator', 'dispatch', '--brief', '--work-dir', cwd,
        '--dsh-session', exec.agent.session.id, '--task-type', '<design|debug|optimize>', '--goal', '<deliverable and acceptance criteria>']
      const sourceHash = createHash('sha256')
      const manifest = JSON.parse(await readFile(new URL('./package.json', import.meta.url), 'utf8'))
      for (const path of [fileURLToPath(import.meta.url), join(root, 'SKILL.md'),
        join(root, 'scripts/verilog_generator/dispatch.py'), join(root, 'scripts/verilog_generator/orchestration.py')]) {
        sourceHash.update(await readFile(path))
      }
      return JSON.stringify({
        workspace: cwd,
        provider: main.provider,
        skill_directory: root,
        python_candidate: python,
        interpreter_status: interpreterStatus,
        runtime_lookup: [...setup, '--check'],
        setup,
        routing_sha256: sourceHash.digest('hex'),
        version: manifest.version,
        bundle_source_sha256: manifest.rvg_bundle_source_sha256,
        dispatch_args: dispatchArgs,
        first_dispatch: interpreterStatus === 'present' ? [python, ...dispatchArgs] : null,
        troubleshooting: ['python', '-B', join(root, 'scripts', 'check_environment.py')],
      })
    },
  }))

  ctx.tools.register(defineTool({
    name: 'verilog_confirm_spec',
    description: 'Present the pending RTL specification question to the human and wait for their UI answer. Only this answer can authorize the presented revision.',
    parameters: {},
    output: { schema: { type: 'string' }, render: (_args, value) => [{ type: 'text', text: value }] },
    async execute(_args, exec) {
      if (!exec.agent || !exec.callId) throw new Error('A live user question requires a session and call ID')
      const cwd = await realpath(await ctx.workingDirectory.ensure(exec.agent, exec.signal))
      const roots = await Promise.all(['spec.json', 'model.py'].map(async name =>
        (await stat(join(cwd, name)).catch(e => { if (e.code !== 'ENOENT') throw e }))?.isFile()))
      const legacy = roots.some(Boolean)
      const folder = join(cwd, legacy ? '.readable-verilog' : 'reports/workflow')
      if (await realpath(folder) !== folder) throw new Error('Unsafe workflow directory')
      const pending = await readRecord(folder, 'last-run.json')
      const session = exec.agent.session.id
      if (pending.task?.dsh_session !== session || pending.next_action?.kind !== 'ask_user') {
        throw new Error('No pending question for this DSH session')
      }
      const formal = pending.status === 'await_confirmation'
      const state = formal ? await readRecord(folder, 'state.json') : null
      const revision = pending.revision
      const specPath = join(cwd, legacy ? 'spec.json' : 'docs/spec/spec.json')
      async function matchesRevision() {
        return await realpath(specPath) === specPath &&
          createHash('sha256').update(await readFile(specPath)).digest('hex') === revision
      }
      if (formal && (state.presented !== revision || state.dsh_session !== session || !/^[a-f0-9]{32}$/.test(state.challenge))) {
        throw new Error('Specification presentation is stale; run dispatch again')
      }
      if (formal && !await matchesRevision()) throw new Error('Specification file changed; present the new revision')
      const yes = '确认当前版本'
      const question = formal ? { id: 'spec', question: pending.question,
        detail: `${pending.task.objective}\n${pending.documents}\nSHA-256: ${revision}`,
        options: [{ label: yes }, { label: '需要修改' }] } : { id: 'spec', question: pending.next_action.question }
      const { answers } = await ctx.userQuestions.ask({ agent: exec.agent, signal: exec.signal, questions: [question] })
      const challenge = formal ? state.challenge : pending.task.question_challenge
      if (!formal && !challenge) return JSON.stringify({ answers })
      if (!/^[a-f0-9]{32}$/.test(challenge)) throw new Error('Invalid question identity')
      const approved = answers.length === 1 && answers[0].id === 'spec' && (formal
        ? answers[0].selected.length === 1 && answers[0].selected[0] === yes && !answers[0].custom
        : Boolean(answers[0].custom?.trim()))
      const current = await readRecord(folder, formal ? 'state.json' : 'task.json')
      if (current.dsh_session !== session || (formal
        ? current.challenge !== challenge || current.presented !== revision || !await matchesRevision()
        : current.question_challenge !== challenge)) {
        throw new Error('Specification or questions changed while waiting for the user')
      }
      const receipt = { session, revision: formal ? revision : null, challenge, call_id: exec.callId, approved }
      const tmp = join(folder, `.approval-${randomUUID()}.tmp`)
      try {
        await writeFile(tmp, JSON.stringify(receipt), { flag: 'wx' })
        await rename(tmp, join(folder, `spec-approval-${challenge}.json`))
      } finally {
        await unlink(tmp).catch(e => { if (e.code !== 'ENOENT') throw e })
      }
      return JSON.stringify(formal && approved ? { approved, dispatch_args: ['--work-dir', cwd, '--confirm', revision] } : { approved, answers })
    },
  }))
}
