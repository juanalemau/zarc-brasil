# Decisões

Formato: data — decisão — motivo — alternativa descartada.

- **2026-12-01** — Projeto público, API gratuita, código MIT. — Dar acesso aberto ao ZARC e regras estaduais para devs e pessoas do agro. — Produto pago/fechado.
- **2026-12-01** — Usar a fonte oficial do MAPA (dados abertos) em vez de depender da Agritec/Embrapa. — Dados já são abertos (CC-BY); Agritec é paga — grátis só um teste único de 1 mês ou 1.000 req., depois R$ 250/mês (PDF oficial AgroAPI). — Revender/espelhar a Agritec.
- **2026-12-01** — Concorrentes estudados só por fontes públicas e uso legítimo. — Segurança jurídica de um projeto público. — Descompilar apps ou burlar autenticação.
- **2026-12-02** — O MVP inclui, além da API HTTP: **servidor MCP** (para assistentes de IA), **exemplos copiáveis** (curl, JavaScript, Python) e **arquivos prontos para baixar** (JSON e Parquet por safra). — Os usuários aproveitam os dados de várias formas; o único MCP do agro hoje depende da Agritec paga. — MVP só com a API HTTP.
- **2026-12-02** — Nome definitivo: **zarc-brasil**. — Escolha do Juan; nome descritivo e fácil de achar. — zarc-api, agrocalendario.
- **2026-12-02** — Não usar o REA (morluto/rea) para estudar concorrentes. — A Agritec roda nos servidores da Embrapa (o REA não enxerga), os endpoints já estão na documentação pública, há risco jurídico em descompilar app de órgão público e o setup mexe na configuração global. A pesquisa por fontes públicas já mostrou as lacunas. — Engenharia reversa do app Plantio Certo.
