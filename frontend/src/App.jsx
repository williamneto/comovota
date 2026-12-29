import { useState } from 'react'
import Deputado from './Deputado.jsx'

export default function App() {
  const [nome, setNome] = useState('')
  const [deputados, setDeputados] = useState([])
  const [escolhido, setEscolhido] = useState(null)
  const [mensagem, setMensagem] = useState('')

  async function buscar(evento) {
    evento.preventDefault()
    setMensagem('Buscando...')
    setDeputados([])
    setEscolhido(null)

    try {
      const resposta = await fetch(`/api/deputados?nome=${encodeURIComponent(nome)}`)
      if (!resposta.ok) throw new Error(resposta.status)
      const dados = await resposta.json()
      setDeputados(dados)
      if (dados.length === 1) setEscolhido(dados[0])
      setMensagem(dados.length ? '' : 'Nenhum deputado encontrado.')
    } catch {
      setMensagem('Não foi possível buscar. A API está ligada?')
    }
  }

  return (
    <>
      <header className={escolhido ? 'topo compacto' : 'topo'}>
        <img className="logo" src="/logo.svg" alt="Como Vota" />

        <form onSubmit={buscar}>
          <input
            value={nome}
            onChange={(e) => setNome(e.target.value)}
            placeholder="Nome do deputado"
            minLength={3}
            required
          />
          <button>Buscar</button>
        </form>
      </header>

      {!escolhido && deputados.length === 0 && (
        <section className="intro">
          <h1>Veja com quem cada deputado <span>realmente vota</span>.</h1>
        </section>
      )}

      <p>{mensagem}</p>

      {escolhido ? (
        <Deputado
          key={escolhido.id}
          deputado={escolhido}
          voltar={() => setEscolhido(null)}
        />
      ) : (
        <ul>
          {deputados.map((d) => (
            <li key={d.id}>
              <img src={d.foto} alt="" width="48" />
              <button onClick={() => setEscolhido(d)}>
                {d.nome} ({d.partido}-{d.uf})
              </button>
            </li>
          ))}
        </ul>
      )}
      <footer className="fonte">Fonte: Dados Abertos da Câmara dos Deputados.</footer>
    </>
  )
}