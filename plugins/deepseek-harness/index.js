import { basename, dirname, join, resolve, sep } from 'node:path'
import { lstat, readFile, realpath, rename, stat, unlink, writeFile } from 'node:fs/promises'
import { createHash, randomUUID } from 'node:crypto'
import { homedir } from 'node:os'
import { fileURLToPath } from 'node:url'
import { apply as registerFilesystem } from '@deepseek-ai/dsh-skill-filesystem'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'readable-verilog-suite'
export const inject = ['skills', 'tools', 'workingDirectory', 'userQuestions']

function hasScopeAnswer(question, answer) {
  if (!answer || answer.id !== question.id) return false
  const choices = question.options ?? []
  if (answer.selected?.length) {
    return answer.selected.length === 1 && choices.some(o => o.label === answer.selected[0])
  }
  const text = answer.custom?.trim()
  return Boolean(text) && !(choices.length > 1 && /^(可以|好[的]?|同意|确认|是|ok|yes)[。.！!]?$/i.test(text))
}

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
    description: 'Locate the RTL runtime once. Execute first_dispatch from the workspace, or runtime_lookup if needed. For a new design, append --spec-question with the question and clickable answer labels to first_dispatch. If requirements are complete, use one scope-confirmation choice.',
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
      async function reviewMarkdown() {
        const base = resolve(pending.documents)
        const expectedParent = legacy ? folder : join(cwd, 'docs/spec/revisions')
        const entries = Object.entries(state.review_hashes ?? {})
        const assets = Object.entries(state.asset_hashes ?? {})
        if (dirname(base) !== expectedParent || !new RegExp(`^spec-${revision}-[0-9a-f]{12}-(svg|wavejson)$`).test(basename(base)) || !entries.length) {
          throw new Error('Missing current Markdown review files; run dispatch again')
        }
        if (!assets.length) throw new Error('Missing review asset hashes; run dispatch again')
        for (const [rel, sha] of assets) {
          const file = resolve(cwd, rel)
          if (!file.startsWith(base + sep) || await realpath(file) !== file ||
              createHash('sha256').update(await readFile(file)).digest('hex') !== sha) {
            throw new Error('Specification asset changed; run dispatch again')
          }
        }
        const sections = []
        for (const [rel, sha] of entries) {
          const file = resolve(cwd, rel)
          const module = basename(dirname(file))
          if (dirname(dirname(file)) !== base || basename(file) !== `${module}_spec.md` || await realpath(file) !== file) {
            throw new Error('Unexpected specification Markdown path')
          }
          const body = await readFile(file)
          if (createHash('sha256').update(body).digest('hex') !== sha) throw new Error('Specification Markdown changed; run dispatch again')
          const link = rel.split('/').map(encodeURIComponent).join('/')
          const prefix = link.slice(0, link.lastIndexOf('/') + 1)
          const markdown = body.toString('utf8').replace(/\]\(((?:waveforms|model_cases)\/[\w$.-]+)\)/g, `](${prefix}$1)`)
          sections.push(`[打开 ${basename(file)}](${link})\n\n${markdown}`)
        }
        return sections.join('\n\n---\n\n')
      }
      const yes = '确认当前版本'
      const question = formal ? { id: 'spec', question: '请审阅本版规格正文，确认或提出修改。',
        intent: { kind: 'plan-review', approve: yes },
        detail: pending.question + '\n\n' + await reviewMarkdown(),
        options: [{ label: yes }, { label: '需要修改' }] } : { id: 'spec', question: pending.next_action.question }
      const scopeQuestions = !formal && pending.spec_questions?.length ? pending.spec_questions : null
      const questions = scopeQuestions ? scopeQuestions.map((item, i) => {
        const text = typeof item === 'string' ? item : item.question
        return { id: `spec_${i + 1}`, question: i === 0 && pending.task.objective ? `本次范围：${pending.task.objective}\n\n${text}` : text,
          ...(item.options && { options: item.options.map(label => ({ label })) }) }
      }) : [question]
      const challenge = formal ? state.challenge : pending.task.question_challenge
      const continuation = pending.next_action.after_user_reply ?? {
        kind: 'edit_spec', path: pending.next_action.path,
        instruction: '将用户回答写入指定规格，保持已确认的判断依据，再执行续跑命令。',
        resume_after_work: pending.next_action.argv_after_answers ?? pending.next_action.resume_after_work,
      }
      if (!formal && continuation.resume_after_work && !continuation.resume_after_work.includes('--brief')) {
        continuation.resume_after_work = [...continuation.resume_after_work, '--brief']
      }
      if (challenge && !/^[a-f0-9]{32}$/.test(challenge)) throw new Error('Invalid question identity')
      let priorAnswers = []
      if (scopeQuestions && challenge) {
        const prior = await readRecord(folder, `spec-approval-${challenge}.json`).catch(e => {
          if (e.code !== 'ENOENT') throw e
        })
        if (prior?.call_id && prior.session === session && prior.challenge === challenge &&
          prior.revision === null && Array.isArray(prior.answers)) {
          const current = await readRecord(folder, 'task.json')
          if (current.dsh_session !== session || current.question_challenge !== challenge) throw new Error('Scope questions changed; run dispatch again')
          priorAnswers = prior.answers
          if (prior.approved && questions.every(q => priorAnswers.some(a => hasScopeAnswer(q, a)))) {
            return JSON.stringify({ answered: true, answers: priorAnswers, next_action: continuation })
          }
        }
      }
      const remaining = questions.filter(q => !priorAnswers.some(a => hasScopeAnswer(q, a)))
      const reply = await ctx.userQuestions.ask({ agent: exec.agent, signal: exec.signal, questions: remaining })
      const answers = scopeQuestions ? questions.flatMap(q =>
        [...priorAnswers, ...reply.answers].filter(a => hasScopeAnswer(q, a)).slice(0, 1)) : reply.answers
      const answered = answers.length === questions.length && questions.every(q =>
        answers.some(a => a.id === q.id && (a.selected?.length || a.custom?.trim())))
      if (!formal && !challenge) return JSON.stringify({ answered, answers, ...(answered && { next_action: continuation }) })
      const approved = formal
        ? answered && answers[0].selected.length === 1 && answers[0].selected[0] === yes && !answers[0].custom
        : answered
      const current = await readRecord(folder, formal ? 'state.json' : 'task.json')
      if (current.dsh_session !== session || (formal
        ? current.challenge !== challenge || current.presented !== revision || !await matchesRevision()
        : current.question_challenge !== challenge)) {
        throw new Error('Specification or questions changed while waiting for the user')
      }
      if (formal && approved) await reviewMarkdown()
      const receipt = { session, revision: formal ? revision : null, challenge, call_id: exec.callId, approved }
      if (scopeQuestions) receipt.answers = answers
      const tmp = join(folder, `.approval-${randomUUID()}.tmp`)
      try {
        await writeFile(tmp, JSON.stringify(receipt), { flag: 'wx' })
        await rename(tmp, join(folder, `spec-approval-${challenge}.json`))
      } finally {
        await unlink(tmp).catch(e => { if (e.code !== 'ENOENT') throw e })
      }
      if (!formal) return JSON.stringify({ answered, answers, next_action: answered ? continuation : {
        kind: 'ask_user', tool: 'verilog_confirm_spec', instruction: '部分问题尚未选定，请再次调用，只补问剩余项。'
      } })
      return JSON.stringify(approved ? { approved, dispatch_args: ['--brief', '--work-dir', cwd, '--confirm', revision] } : { approved, answers })
    },
  }))
}
