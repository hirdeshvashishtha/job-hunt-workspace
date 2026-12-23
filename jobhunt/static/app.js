const statuses = ['lead','applied','screen','interview','offer','rejected','archived']
const $ = selector => document.querySelector(selector)
const editor = $('#editor')
let editing = null
let applications = []
const split = value => value.split(',').map(s => s.trim()).filter(Boolean)
function el(tag, text) {
  const node = document.createElement(tag)
  if (text !== undefined) node.textContent = text
  return node
}
function button(label, action) {
  const node = el('button', label)
  node.type = 'button'
  node.addEventListener('click', () => safe(action))
  return node
}
async function api(path, options = {}) {
  const res = await fetch('/api/' + path, {
    ...options, headers: {'Content-Type':'application/json', ...options.headers},
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(typeof body.detail === 'string' ? body.detail : 'Request failed: ' + res.status)
  }
  return res.json()
}
async function safe(action) {
  $('#error').textContent = ''
  try { await action() } catch (err) { $('#error').textContent = err.message }
}
for (const status of statuses) {
  for (const select of [editor.elements.status, $('#filter')]) {
    const option = el('option', status)
    option.value = status
    select.append(option)
  }
}
function resetEditor() {
  editing = null
  editor.reset()
  $('#form-title').textContent = 'Add application'
  $('#cancel').hidden = true
}
function edit(item) {
  editing = item.id
  for (const key of ['company','title','status','url','notes','follow_up','interview'])
    editor.elements[key].value = item[key] || ''
  editor.elements.skills.value = item.skills.join(', ')
  $('#form-title').textContent = 'Edit application'
  $('#cancel').hidden = false
  editor.scrollIntoView({behavior:'smooth'})
}
function payload() {
  const data = Object.fromEntries(new FormData(editor))
  data.skills = split(data.skills)
  for (const key of ['url','follow_up','interview']) data[key] ||= null
  return data
}
async function detail(item, kind) {
  const result = kind === 'history'
    ? await api('applications/' + item.id + '/history')
    : kind === 'ai'
      ? await api('applications/' + item.id + '/ai-prep', {method:'POST'})
      : await api('interview-questions', {method:'POST', body:JSON.stringify(item)})
  $('#details').replaceChildren(el('h3', item.company + ' — ' + item.title), el('pre', JSON.stringify(result, null, 2)))
}
function renderList() {
  const list = $('#applications')
  list.replaceChildren()
  if (!applications.length) list.append(el('p', 'No matching applications.'))
  for (const item of applications) {
    const card = el('article')
    card.append(el('h3', item.company + ' — ' + item.title), el('p', 'Status: ' + item.status))
    if (item.skills.length) card.append(el('p', 'Skills: ' + item.skills.join(', ')))
    if (item.follow_up) card.append(el('p', 'Follow-up: ' + item.follow_up))
    if (item.interview) card.append(el('p', 'Interview: ' + item.interview))
    if (item.url) {
      const link = el('a', 'Job posting')
      link.href = item.url
      link.target = '_blank'
      link.rel = 'noopener noreferrer'
      card.append(link)
    }
    card.append(button('Edit', () => edit(item)), button('History', () => detail(item, 'history')),
      button('Interview prep', () => detail(item, 'questions')), button('AI prep', () => detail(item, 'ai')))
    list.append(card)
  }
}
async function refresh() {
  const params = new URLSearchParams()
  if ($('#search').value) params.set('q', $('#search').value)
  if ($('#filter').value) params.set('status', $('#filter').value)
  const [items, dash] = await Promise.all([api('applications?' + params), api('dashboard')])
  applications = items
  renderList()
  $('#counts').replaceChildren(...Object.entries(dash.counts).map(([key, n]) => el('div', key + ': ' + n)))
  for (const [selector, items] of [['#due', dash.due], ['#interviews', dash.upcoming_interviews]]) {
    $(selector).replaceChildren(...(items.length ? items.map(i => el('li', i.company + ' — ' + i.title + ' (' + (selector === '#due' ? i.follow_up : i.interview) + ')')) : [el('li', 'None')]))
  }
}
editor.addEventListener('submit', event => {
  event.preventDefault()
  safe(async () => {
    await api('applications' + (editing === null ? '' : '/' + editing), {
      method: editing === null ? 'POST' : 'PUT', body:JSON.stringify(payload()),
    })
    resetEditor()
    await refresh()
  })
})
$('#cancel').addEventListener('click', resetEditor)
$('#filter').addEventListener('change', () => safe(refresh))
$('#search').addEventListener('change', () => safe(refresh))
$('#match').addEventListener('submit', event => {
  event.preventDefault()
  safe(async () => {
    const data = new FormData(event.target)
    const result = await api('match', {method:'POST', body:JSON.stringify({
      user_skills:split(data.get('user')), job_skills:split(data.get('job')),
    })})
    $('#match-result').textContent = JSON.stringify(result, null, 2)
  })
})
safe(refresh)
