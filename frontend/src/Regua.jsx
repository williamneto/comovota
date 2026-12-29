// onde cada sigla aparece: acima (true) ou abaixo da linha
const ROTULOS = { PT: true, PSOL: false, PSB: true, PSD: false, MDB: true, PL: false, NOVO: true }

const x = (posicao) => 10 + 33 * posicao

export default function Regua({ posicao, partidos, foto }) {
  return (
    <section className="cartao regua">
      <h2>Com quais partidos vota</h2>

      <svg viewBox="0 0 350 150" role="img" aria-label="Posição entre os partidos, da esquerda para a direita">
        <line x1="10" y1="110" x2="340" y2="110" stroke="#5fa0a8" strokeWidth="6" strokeLinecap="round" />

        {partidos
          .filter((p) => p.partido in ROTULOS)
          .map((p) => (
            <g key={p.partido} fill="#fff">
              <circle cx={x(p.posicao)} cy="110" r="6" />
              <text x={x(p.posicao)} y={ROTULOS[p.partido] ? 92 : 136} textAnchor="middle" fontSize="12">
                {p.partido}
              </text>
            </g>
          ))}

        {posicao !== null && (
          <g transform={`translate(${x(posicao)} 0)`}>
            <line y1="48" y2="110" stroke="#f5dfa6" strokeWidth="3" />
            <clipPath id="redondo">
              <circle cy="30" r="22" />
            </clipPath>
            <image href={foto} x="-22" y="6" width="44" height="56" clipPath="url(#redondo)" />
            <circle cy="30" r="22" fill="none" stroke="#f5dfa6" strokeWidth="3" />
            <circle cy="110" r="9" fill="#f5dfa6" />
          </g>
        )}
      </svg>

      <div className="lados">
        <span>← Esquerda</span>
        <span>Direita →</span>
      </div>

      <p>
        {posicao === null
          ? 'Poucas votações para calcular a posição.'
          : 'Posição calculada só pelas votações: quem vota parecido fica perto. Hoje, isso reflete bastante a disputa entre governo e oposição.'}
      </p>
    </section>
  )
}