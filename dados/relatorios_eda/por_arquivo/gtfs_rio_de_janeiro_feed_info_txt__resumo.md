# EDA preliminar: gtfs_rio-de-janeiro/feed_info.txt

## Resumo
- Linhas analisadas: 1
- Colunas: 10
- Delimitador detectado: `,`
- Duplicatas de linha (na amostra): 0
- Amostragem aplicada: nao
- Aderencia ao Desafio II (desvios/impactos SPPO): fraco (2/10)
- Aderencia ao Desafio III (alerta preditivo de ocorrencias): fraco (2/10)
- Tags detectadas: temporal

## Features recomendadas (alta/media)
- Nenhuma feature com prioridade media/alta.

## Colunas para limpeza/validacao
- Missing >= 80%:
  - feed_contact_url (100.00%)
- Baixo sinal para modelagem (prioridade baixa):
  - feed_start_date (score=3)
  - feed_end_date (score=3)
  - feed_id (score=1)
  - feed_version (score=0)
  - feed_publisher_name (score=-1)
  - feed_publisher_url (score=-1)
  - feed_lang (score=-1)
  - default_lang (score=-1)
  - feed_contact_email (score=-1)
  - feed_contact_url (score=-6)

## Correlacoes numericas (absolutas)
- Menos de 2 colunas numericas com correlacao calculavel.

## Proximos passos sugeridos
- Enriquecer com dados de chuva/ocorrencias em janelas de 30 a 120 minutos.
- Construir features espaco-temporais por trecho/linha/parada.
- Medir impacto em atraso, confiabilidade e pontos/passageiros afetados.