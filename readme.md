# 🤖 Robô Florestal - Automação SEI
**Desenvolvido por RUDIERI MACHADO**

## 📋 Introdução

Este robô de automação foi desenvolvido para interagir com o sistema SEI (Sistema Eletrônico de Informações) e automatizar o preenchimento de certificados fitossanitários. O sistema processa dados de planilhas Excel e preenche formulários web de forma automatizada, otimizando o processo e reduzindo erros manuais.

## 🔧 Configuração Inicial

### 1. Instalação das Dependências

```bash
pip install -r requirements.txt
```

### 2. Configuração do Arquivo .env

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
# === CREDENCIAIS DE LOGIN ===
LOGIN_EMAIL=seu_email@exemplo.com
LOGIN_PASSWORD=sua_senha

# === CONFIGURAÇÕES DO SISTEMA ===
SEI_LOGIN_URL=https://sei.agro.gov.br/sei/controlador_externo.php?acao=usuario_externo_logar&id_orgao_acesso_externo=0

# === DIRETÓRIOS DE TRABALHO ===
TARGET_EXECUTION_DIRECTORY=\\caminho\para\seus\arquivos\excel

# === ASSINATURA DIGITAL ===
DIGITAL_SIGNATURE_PASSWORD=sua_senha_assinatura
RESPONSIBLE_TITLE=Responsável Técnico

# === CONFIGURAÇÕES OPCIONAIS ===
ELEMENT_TIMEOUT=10
ACTION_INTERVAL=0.5
IMAGE_CONFIDENCE=0.6
```

### 3. Pré-requisitos do Sistema

- **Python 3.8+**
- **Firefox Browser** instalado
- **Geckodriver** no PATH do sistema
- Pasta `img/` com todas as imagens de referência necessárias



## 📁 Estrutura do Projeto

### Arquivos Principais

* **`main.py`**:
    * **Função:** Orquestrador principal do robô. Gerencia o fluxo de execução, a leitura das abas de controle, a iteração sobre os arquivos Excel e a chamada sequencial das tarefas.
    * **Responsabilidades:**
        * Configuração do sistema de logs.
        * Identificação e listagem de arquivos Excel.
        * Leitura do arquivo `controle_abas.txt` para definir a ordem de processamento.
        * Chamada das tarefas (`tarefa0` a `tarefa6`) para cada linha/aba da planilha.
        * Movimentação de arquivos de controle para a pasta de concluídos após o processamento.
        * Tratamento de exceções e interrupções.

* **`tarefa0.py`**:
    * **Função:** Define qual coluna da planilha Excel será utilizada para extração de dados.
    * **Responsabilidades:**
        * Verifica o arquivo `coluna.txt` para determinar a coluna inicial.
        * Incrementa a coluna a ser processada com base na execução anterior ou define uma padrão (coluna 3, índice 2) se não houver registro.
        * Atualiza o arquivo de configuração `caminho_planilha.json` com a coluna selecionada (em memória).

* **`tarefa1.py`**:
    * **Função:** Realiza o login no sistema web.
    * **Responsabilidades:**
        * Inicia o navegador Firefox via Selenium.
        * Navega até a URL de login do sistema.
        * Maximiza a janela do navegador e garante que o Caps Lock esteja desativado.
        * Preenche os campos de e-mail e senha e clica no botão de login.

* **`tarefa2.py`**:
    * **Função:** Navega dentro do sistema após o login, até a página de preenchimento do certificado.
    * **Responsabilidades:**
        * Clica no botão do menu principal.
        * Acessa um submenu específico.
        * Interage com campos de filtro (digitando termos como "TFQ", "mapa", "sc").
        * Rola a página para garantir que todos os elementos estejam carregados.
        * Seleciona e clica no item "Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado".

* **`tarefa3.py`**:
    * **Função:** Realiza os cliques iniciais necessários para abrir e preparar o formulário do certificado.
    * **Responsabilidades:**
        * Aguarda a visibilidade de elementos na tela (usando Selenium e reconhecimento de imagem).
        * Clica no elemento para abrir o certificado, com um mecanismo de fallback para reconhecimento de imagem se o clique via Selenium falhar.

* **`tarefa4.py`**:
    * **Função:** Preenche os campos adicionais do formulário com dados da planilha Excel.
    * **Responsabilidades:**
        * Ajusta o zoom da página do navegador para otimizar o reconhecimento de imagem.
        * Extrai o número do certificado e outros dados da planilha.
        * Localiza e preenche campos específicos no formulário, utilizando reconhecimento de imagem (`pyautogui`) para encontrar a posição correta.

* **`tarefa5.py`**:
    * **Função:** Gerencia a abertura do arquivo Excel associado a cada certificado, interagindo com o sistema operacional.
    * **Responsabilidades:**
        * Simula pressionamentos de `Tab` e `Espaço` para interagir com menus do sistema.
        * Localiza e clica em um ícone de pasta (`img/pasta.PNG`).
        * Navega até a subpasta correspondente ao número do certificado usando o teclado.
        * Abre o arquivo Excel relevante com um duplo clique.

* **`tarefa6.py`**:
    * **Função:** Finaliza o processo de preenchimento, incluindo a assinatura do documento no sistema.
    * **Responsabilidades:**
        * Extrai o número do certificado e outros dados necessários da planilha.
        * Localiza campos como "cargo" e "assinar" na tela.
        * Preenche o campo "Responsável Técnico" e a senha.
        * Realiza os cliques e interações de teclado para assinar o documento.

* **`verifica_erro.py`**:
    * **Função:** Módulo auxiliar para detectar pop-ups de erro na tela.
    * **Responsabilidades:**
        * Verifica a presença de uma imagem de pop-up de erro predefinida (`img/erro_popup.png`) na tela.
        * Registra a ocorrência de erro no log se detectado.

## 🔄 Processo de Execução do Robô

### Fluxo Principal

O robô executa as seguintes etapas de forma sequencial:

#### 1. **Tarefa 0 - Seleção de Coluna** 📊
- Define automaticamente qual coluna da planilha Excel será processada
- Verifica o arquivo `coluna.txt` para determinar a próxima coluna
- Atualiza configurações em memória

#### 2. **Tarefa 1 - Login no Sistema** 🔐
- Abre o navegador Firefox
- Navega para a URL do SEI
- Preenche credenciais de login automaticamente
- Maximiza janela e desativa Caps Lock

#### 3. **Tarefa 2 - Navegação no Sistema** 🧭
- Acessa menus do sistema SEI
- Aplica filtros de busca ("TFQ", "mapa", "sc")
- Localiza e seleciona o certificado TFQ Desdobrado

#### 4. **Tarefa 3 - Preenchimento Inicial** 📝
- Aguarda carregamento da tela de dados
- Preenche campo "Especificação" com dados da planilha
- Preenche campo "Pessoa Jurídica" (CNPJ)
- Abre o formulário do certificado

#### 5. **Tarefa 4 - Preenchimento Detalhado** 📋
- Ajusta zoom da página para melhor reconhecimento
- Preenche campos do certificado usando reconhecimento de imagem
- Processa seções 1, 2, 3 e 4 do formulário
- Salva e fecha o formulário

#### 6. **Tarefa 5 - Seleção de Arquivos** 📁
- Abre pasta de atalhos do sistema
- Navega até subpasta do certificado específico
- Seleciona arquivo Excel correspondente

#### 7. **Tarefa 6 - Finalização e Assinatura** ✍️
- Adiciona arquivo ao processo
- Marca como "nato-digital"
- Clica em "Peticionar"
- Preenche dados de assinatura
- Assina digitalmente o documento
- Verifica erros no processo

### Controle de Execução

O robô utiliza um sistema de controle baseado em arquivos:

- **`controle_abas.txt`**: Lista as abas a serem processadas
- **`caminho_planilha.json`**: Configurações da planilha atual
- **`coluna.txt`**: Controle da coluna sendo processada
- **Logs**: Registro detalhado de todas as operações

## 🚀 Como Executar

### Execução Simples
```bash
python main.py
```

### Execução com Logs Detalhados
```bash
python main.py > execucao.log 2>&1
```

## 📊 Monitoramento

### Logs
- Logs são salvos automaticamente na pasta `logs/`
- Formato: `robo_sei_YYYYMMDD_HHMMSS.log`
- Contém informações detalhadas de cada etapa

### Arquivos de Controle
- `controle_abas.txt`: Status de cada aba (PENDENTE/OK/ERRO)
- Arquivos concluídos são movidos para pasta `concluidos/`

## ⚠️ Segurança

### Dados Sensíveis
- **NUNCA** commite o arquivo `.env` no repositório
- Mantenha credenciais seguras e atualizadas
- Use senhas fortes para login e assinatura digital

### Backup
- Faça backup regular dos arquivos de configuração
- Mantenha cópias das imagens de referência
- Documente alterações nas configurações

## 🛠️ Manutenção

### Atualizações de Imagens
- Capture novas imagens se a interface do sistema mudar
- Mantenha resolução e qualidade consistentes
- Teste reconhecimento após alterações

### Monitoramento de Erros
- Verifique logs regularmente
- Monitore taxa de sucesso das execuções
- Ajuste timeouts se necessário

## 📞 Suporte

**Desenvolvedor:** RUDIERI MACHADO

Para suporte técnico ou dúvidas sobre o funcionamento do robô, consulte os logs de execução e a documentação técnica dos módulos individuais.

