const form = document.querySelector('#editor');
const keyField = document.querySelector('#chave');
const valueField = document.querySelector('#valor');
const result = document.querySelector('#response');
const requestLine = document.querySelector('#request-line');
const health = document.querySelector('#health');

async function checkHealth() {
  try {
    const response = await fetch('/health', {cache: 'no-store'});
    health.textContent = response.ok ? 'Redis conectado · PONG' : 'Redis indisponível';
  } catch {
    health.textContent = 'API indisponível';
  }
}

async function execute(method) {
  if (!form.reportValidity()) return;
  const path = '/api/valores/' + encodeURIComponent(keyField.value);
  const buttons = [...document.querySelectorAll('button')];
  buttons.forEach(button => { button.disabled = true; });
  try {
    const options = {method, cache: 'no-store'};
    if (method === 'PUT') {
      options.headers = {'Content-Type': 'application/json'};
      options.body = JSON.stringify({valor: valueField.value});
    }
    const response = await fetch(path, options);
    requestLine.textContent = `${method} ${path} · HTTP ${response.status}`;
    result.textContent = response.status === 204 ? 'Chave excluída.' : JSON.stringify(await response.json(), null, 2);
  } catch {
    requestLine.textContent = `${method} ${path}`;
    result.textContent = 'Não foi possível acessar a API.';
  } finally {
    buttons.forEach(button => { button.disabled = false; });
    await checkHealth();
  }
}

form.addEventListener('submit', event => { event.preventDefault(); execute('PUT'); });
document.querySelector('#consultar').addEventListener('click', () => execute('GET'));
document.querySelector('#excluir').addEventListener('click', () => execute('DELETE'));
checkHealth();
