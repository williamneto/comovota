import { useEffect, useState } from 'react'

const porcento = (parte, total) => (total ? Math.round((100 * parte) / total) : 0)

async function pegar(url) {
  const resposta = await fetch(url)
  if (!resposta.ok) throw new Error(resposta.status)
  return resposta.json()
}

export default function Deputado({ deputado }) {
  const [dados, setDados] = useState(null)
  const [erro, setErro] = useState('')

  useEffect(() => {
    Promise.all([
      pegar(`/api/deputados/${deputado.id}/alinhamento`),
      pegar(`/api/deputados/${deputado.id}/temas`),
    ])
      .then(([alinhamento, temas]) => setDados({ ...alinhamento, temas }))
      .catch(() => setErro('Não foi possível carregar os dados.'))
  }, [deputado.id])

  return (
    <main>
      <header className="perfil-topo">
        <img src={deputado.foto} alt="" width="96" />
        <div>
          <h1>{deputado.nome}</h1>
          <p>{deputado.partido} · {deputado.uf}</p>
        </div>
      </header>

      {erro && <p>{erro}</p>}
      {!dados && !erro && <p>Carregando...</p>}

      {dados && (
        <div className="grade">
          <section className="cartao">
            <h2>Com o governo</h2>
            <div className="grande">
              {porcento(dados.governo.iguais, dados.governo.total)}%
            </div>
            <p>
              Votou como o governo orientou em {dados.governo.iguais} de{' '}
              {dados.governo.total} votações.
            </p>

            <h2>Temas que mais propôs em 2025</h2>
            <ol>
              {dados.temas.map((t) => (
                <li key={t.tema}>{t.tema} ({t.projetos})</li>
              ))}
            </ol>
          </section>

          <section className="cartao">
            <h2>Com cada partido</h2>
            <ul>
              {dados.partidos.map((p) => (
                <li className="linha-partido" key={p.partido}>
                  <span>{p.partido}</span>
                  <div className="trilho">
                    <div className="barra" style={{ width: `${p.percentual}%` }} />
                  </div>
                  <strong>{p.percentual}%</strong>
                </li>
              ))}
            </ul>
          </section>
        </div>
      )}
    </main>
  )
}