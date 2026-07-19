# Market Pulse — Dashboard de Pesquisa de Mercado

Dashboard interativo desenvolvido em Streamlit para complementar uma atividade de Excel e PowerPoint. O projeto transforma uma base de pesquisa de produto em uma experiência executiva de Data Viz.

## Diferenciais

- Limpeza automática da base: 122 registros brutos → 100 respondentes únicos;
- Filtros por faixa etária, gênero, satisfação e recomendação;
- KPIs atualizados em tempo real;
- Renda média por faixa etária e status de satisfação;
- Distribuição da satisfação por gênero;
- Consulta individual por ID;
- Auditoria das etapas de tratamento;
- Download da base filtrada em CSV.

## Executar localmente

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Publicar no Streamlit Community Cloud

1. Crie um repositório no GitHub e envie todos os arquivos desta pasta.
2. Acesse o Streamlit Community Cloud e escolha **Create app**.
3. Selecione o repositório e a branch principal.
4. Em **Main file path**, informe `app.py`.
5. Clique em **Deploy**.
6. Teste o link publicado em uma janela anônima antes de enviá-lo aos avaliadores.

O projeto não utiliza senhas, banco externo ou variáveis secretas.
