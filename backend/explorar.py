import pandas as pd

votacoes = pd.read_csv("dados/votacoes-2025.csv", sep=";", encoding="utf-8-sig", dtype=str)

print(votacoes.shape)

plenario = votacoes[votacoes["siglaOrgao"] == "PLEN"]
print(len(plenario))

sim = plenario["votosSim"].astype(int)
nao = plenario["votosNao"].astype(int)

nominais = plenario[(sim > 0) | (nao > 0)]
print(len(nominais))

votos = pd.read_csv("dados/votacoesVotos-2025.csv", sep=";", encoding="utf-8-sig", dtype=str)

print(votos.shape)
print(votos.columns.tolist())

votos_nominais = votos[votos["idVotacao"].isin(nominais["id"])]

print(len(votos_nominais))
print(votos_nominais["voto"].value_counts(dropna=False))

orient = pd.read_csv("dados/votacoesOrientacoes-2025.csv", sep=";", encoding="utf-8-sig", dtype=str)

governo = orient[(orient["siglaBancada"] == "Governo") & (orient["orientacao"].isin(["Sim", "Não"]))]
deputado = votos_nominais[votos_nominais["deputado_id"] == "204379"]

junto = deputado.merge(governo[["idVotacao", "orientacao"]], on="idVotacao")
junto = junto[junto["voto"].isin(["Sim", "Não"])]

iguais = (junto["voto"] == junto["orientacao"]).sum()
print(deputado["deputado_nome"].iloc[0], iguais, "de", len(junto))