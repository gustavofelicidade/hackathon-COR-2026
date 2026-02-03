import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
import json

st.set_page_config(page_title="Chegadas BRT", page_icon="🚌", layout="wide", initial_sidebar_state="expanded")
globalState = {}


from Utils.shared_info import global_state
from Componentes.Sidebar.component import Sidebar
from Componentes.ComparaPredicao.component import ComparaPredicao
from Componentes.AnalisePredicao.component import AnalisePredicao


class Dashboard:

    def draw(self):
        st.markdown("# Dashboard de Próximas Chegadas do BRT - SMTR")

        sidebar = Sidebar()
        sidebar.draw()

        # comparacao_predicao = ComparaPredicao()
        # comparacao_predicao.draw()

        analise_predicao = AnalisePredicao()
        analise_predicao.draw()


if __name__ == "__main__":
    dashboard = Dashboard()
    dashboard.draw()

    

        
# def sidebar(sidebar):
#     sidebar.markdown("# Parâmetros do Algoritmo")

#     globalState["quantTentativas"] = sidebar.slider("Quantidade de tentativas", 1, 20, 1)
#     globalState["tamPop"] = sidebar.slider("Tamanho da População", 10, 200, 10, step=2)
#     globalState["numGer"] = sidebar.slider("Número de Gerações", 5, 5000, 100)
#     globalState["probCross"] = sidebar.slider("Probabilidade de Crossover", 70.0, 100.0, 80.0, step=1.0) / 100
#     globalState["probMut"] = sidebar.slider("Probabilidade de Mutação por Gene", 0.0, 5.0, 2.0, step=0.5) / 100
#     globalState["elitismo"] = sidebar.checkbox("Elitismo")
#     globalState["tamTabuleiro"] = sidebar.slider("Tamanho do Tabuleiro", 4, 32, 4)


#     if sidebar.button('Executar Algoritmo'):
#         globalState["executar"] = True


# def printLines(st, x, title=None, color=None):
#     fig = px.line(x, color=color, title=title)
#     fig.update_layout(hovermode="x")
#     st.plotly_chart(fig, use_container_width=True)


# def executa():
#     algogen = AlgoritmoGenetico.AlgoritmoGenetico(
#         globalState["tamPop"], 
#         globalState["numGer"], 
#         globalState["probCross"], 
#         globalState["probMut"], 
#         globalState["elitismo"], 
#         globalState["tamTabuleiro"]
#     )

#     adaptacaoGeracoes, mediaAdaptacaoGeracoes, melhorIndividuo, melhorAdaptacao = algogen.fit()
#     globalState["adaptacaoGeracoes"].append( adaptacaoGeracoes )
#     globalState["mediaAdaptacaoGeracoes"].append( mediaAdaptacaoGeracoes )
#     globalState["melhorIndividuo"].append( stringToList(melhorIndividuo, globalState["tamTabuleiro"]) )
#     globalState["melhorAdaptacao"].append( melhorAdaptacao )


# def imprimeAvaliacao(st):
#     st.markdown("### Melhor Adaptação para cada Geração")
#     df_adaptacao = pd.DataFrame(globalState["adaptacaoGeracoes"]).transpose()
#     df_adaptacao.columns = [ f"Tentativa {i}" for i in range(1, len(df_adaptacao.columns)+1) ]
#     printLines(st, df_adaptacao)

#     st.markdown("### Adaptação Média para cada Geração")
#     df_media = pd.DataFrame(globalState["mediaAdaptacaoGeracoes"]).transpose()
#     df_media.columns = [ f"Tentativa {i}" for i in range(1, len(df_media.columns)+1) ]
#     printLines(st, df_media)

#     st.markdown("### Melhor Indivíduo da Última Geração")
#     for idx, tentativa in enumerate(globalState["melhorIndividuo"]):
#         listaIndividuo = []
#         for elem in tentativa:
#             novaLinha = [ ( [50,50,50] if k == elem else [230,230,230] ) for k in range(0, globalState["tamTabuleiro"])]
#             listaIndividuo.append(novaLinha)
#         listaIndividuo = np.array(listaIndividuo, dtype=np.uint8)

#         fig = px.imshow(
#             listaIndividuo, 
#             x=list(range(1, globalState["tamTabuleiro"]+1)), 
#             y=list(range(1, globalState["tamTabuleiro"]+1)),
#             width=400, height=400,
#             title=f"Tentativa {idx} [adaptação = { globalState['adaptacaoGeracoes'][idx][-1] }]")
#         fig.update_layout(coloraxis_showscale=False)
#         fig.update_xaxes(showticklabels=False)
#         fig.update_yaxes(showticklabels=False)

#         st.plotly_chart(fig, use_container_width=False)

#     # Preparando para download
#     individuos = { f"Tentativa {i+1}" : str(individuo) for i, individuo in enumerate(globalState["melhorIndividuo"]) }
#     adaptacoes = { f"Tentativa {i+1}" : str(adaptacao) for i, adaptacao in enumerate(globalState["melhorAdaptacao"]) }

#     download_dict = {
#         "Melhor Indivíduo por Geração por Tentativa": df_adaptacao.to_dict(),
#         "Média dos Indivíduos por Geração por Tentativa": df_media.to_dict(),
#         "Solução por Tentativa": individuos,
#         "Melhor Adaptação por Tentativa": adaptacoes
#     }
#     st.download_button('Fazer o Download do Experimento', json.dumps(download_dict, ensure_ascii=False), 'experimento.json')



# dashboard()