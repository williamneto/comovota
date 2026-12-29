import { useEffect, useState } from 'react'
import Regua from './Regua.jsx'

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
      pegar(`/api/deputados/${deputado.id}/regua`),
    ])
      .then(([alinhamento, temas, regua]) =>
        setDados({ governo: alinhamento.governo, temas, regua }),
      )
      .catch(() => setErro('Não foi possível carregar os dados.'))
  }, [deputado.id])

  const governo = dados ? porcento(dados.governo.iguais, dados.governo.total) : 0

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
            <div className="grande">{governo}%</div>
            <div className="bolinhas" aria-hidden="true">
              {Array.from({ length: 100 }, (_, i) => (
                <span key={i} className={i < governo ? 'cheia' : ''} />
              ))}
            </div>
            <p>
              De cada 100 votos, {governo} foram como o governo orientou
              ({dados.governo.iguais} de {dados.governo.total} votações).
            </p>
          </section>

          <section className="cartao">
            <h2>Temas que mais propôs</h2>
            <ol className="temas">
              {dados.temas.map((t) => (
                <li key={t.tema}>
                  <div>
                    <span>{t.tema}</span>
                    <strong>{t.projetos}</strong>
                  </div>
                  <i style={{ width: `${porcento(t.projetos, dados.temas[0].projetos)}%` }} />
                </li>
              ))}
            </ol>
            <p className="nota">
              Projetos de lei e PECs apresentados. Um projeto pode ter mais de um tema.
            </p>
          </section>

          <Regua
            posicao={dados.regua.deputado}
            partidos={dados.regua.partidos}
            foto={deputado.foto}
          />
        </div>
      )}
    </main>
  )
}