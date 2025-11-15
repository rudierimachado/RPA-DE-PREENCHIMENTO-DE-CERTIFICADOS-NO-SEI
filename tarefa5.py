#tarefa5.py
import time
import pyautogui
import logging
import os
import pandas as pd
import json
import re # Adicione esta linha para usar expressões regulares, embora não seja estritamente necessário para esta opção, é bom ter.

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False

def localizar_e_clicar_imagem(image_path, region=None, confidence=0.7, timeout=10):
    """
    Localiza e clica em uma imagem usando PyAutoGUI.
    Retorna uma tupla (True/False, (x, y)) se a imagem foi encontrada e clicada.
    """
    if not os.path.exists(image_path):
        logger.warning(f"Arquivo de imagem não encontrado: {image_path}")
        return False, (0, 0)
    try:
        location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, region=region)
        if location:
            x, y = location
            pyautogui.click(x, y)
            logger.info(f"Imagem '{image_path}' encontrada e clicada em ({x}, {y}).")
            return True, (x, y)
    except Exception as e:
        logger.error(f"Erro ao localizar ou clicar na imagem '{image_path}': {e}")
    logger.warning(f"Imagem '{image_path}' não encontrada.")
    return False, (0, 0)


def extrair_numero_certificado(valor):
    """
    Extrai o número do certificado após o hífen.
    Exemplo: "ROHDEN - A000004/25" -> "A000004/25"
    """
    if pd.isna(valor) or valor is None:
        return ""
    valor_str = str(valor)
    if " - " in valor_str:
        return valor_str.split(" - ")[1].strip()
    return valor_str


def obter_numero_certificado(coluna_selecionada):
    """
    Obtém o número do certificado da linha 32 da coluna selecionada.
    """
    try:
        with open("caminho_planilha.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        caminho_excel = config.get("excel_path")
        sheet_name = config.get("sheet_name") # Obtém nome da aba
        
        if not caminho_excel or not os.path.exists(caminho_excel):
            logger.error(f"Arquivo Excel não encontrado: {caminho_excel}")
            return ""
            
        # Lê a aba específica, se definida
        if sheet_name:
            logger.info(f"Lendo certificado da aba: {sheet_name}")
            df = pd.read_excel(caminho_excel, sheet_name=sheet_name, header=None)
        else:
            logger.info("Lendo certificado da aba padrão")
            df = pd.read_excel(caminho_excel, header=None) # Garantido que header=None seja usado
            
        valor_certificado = df.iloc[31, coluna_selecionada]
        
        # *** NOVA LINHA DE LOG AQUI ***
        logger.info(f"Valor bruto lido da planilha (linha 32, coluna {coluna_selecionada+1}): '{valor_certificado}' (Tipo: {type(valor_certificado)})")
        # ******************************

        numero_certificado = extrair_numero_certificado(valor_certificado)
        logger.info(f"Número do certificado extraído: {numero_certificado}")
        return numero_certificado
    except Exception as e:
        logger.error(f"Erro ao obter número do certificado: {e}")
        return ""


def clicar_na_pasta_certificado_por_teclado(numero_certificado):
    """
    Após abrir a pasta, pressiona Tab para focar lista e navega com setas.
    Esta versão normaliza o numero_certificado e gera o mapeamento dinamicamente.
    """
    logger.info("Iniciando 'clicar_na_pasta_certificado_por_teclado'.")
    pyautogui.press('tab')
    time.sleep(0.2)

    # Normaliza o numero_certificado para comparação
    numero_certificado_normalizado = numero_certificado.replace(" ", "").upper().strip()
    logger.debug(f"Número do certificado normalizado para busca: '{numero_certificado_normalizado}'")

    # Extrai o número sequencial do certificado (ex: 3 de A000003/25)
    # Usa expressão regular para encontrar os dígitos após 'A' e antes de '/'
    match = re.search(r'A(\d+)/25', numero_certificado_normalizado)
    
    steps = None
    if match:
        # Converte o número extraído para inteiro
        num_sequencial = int(match.group(1))
        
        # A lógica é: A000003/25 -> 0 steps, A000004/25 -> 1 step, etc.
        # Então, o número de steps é (num_sequencial - 3)
        if num_sequencial >= 3:
            steps = num_sequencial - 3
        else:
            logger.warning(f"Número de certificado inesperado: '{numero_certificado_normalizado}'. Esperado >= A000003/25.")
            
    if steps is None: # Se não encontrou match ou num_sequencial < 3
        logger.error(f"Nenhuma ação configurada ou formato de certificado inválido para: '{numero_certificado_normalizado}' (original: '{numero_certificado}'). O valor não foi encontrado no mapeamento dinâmico.")
        return False

    logger.info(f"Certificado '{numero_certificado_normalizado}' encontrado. Realizando {steps} 'Arrow Down's.")
    for _ in range(steps):
        pyautogui.press('down')
        time.sleep(0.2)
    
    pyautogui.press('enter')
    time.sleep(2)
    logger.info(f"Pasta do certificado '{numero_certificado_normalizado}' aberta com sucesso.")
    return True


def tarefa5(driver=None):
    """
    Executa a Tarefa 5:
      - Pressiona Tab e Espaço.
      - Abre a pasta de atalho.
      - Seleciona a subpasta via teclado conforme certificado.
      - Aguarda 2s, dá duplo clique no Excel dentro da pasta.
    """
    logger.info("Iniciando Tarefa 5")
    try:
        # Atalho: Tab + Espaço para abrir o menu
        pyautogui.press('tab'); time.sleep(0.5)
        pyautogui.press('space'); time.sleep(0.5)

        # Clica no ícone da pasta de atalho
        sucesso, _ = localizar_e_clicar_imagem("img/pasta.PNG")
        if not sucesso:
            logger.error("Não encontrou img/pasta.PNG")
            return False

        # Navega até a subpasta correta
        # Certifique-se de que "coluna_selecionada" é um inteiro válido aqui
        col = json.load(open("caminho_planilha.json", encoding="utf-8")).get("coluna_selecionada", 2)
        
        # Converte para int caso não seja (pode vir como float de algum lugar, embora não devesse)
        col = int(col) 

        cert = obter_numero_certificado(col)
        if not cert:
            logger.error("Não foi possível obter o número do certificado para navegação.")
            return False
        
        if not clicar_na_pasta_certificado_por_teclado(cert):
            logger.error("Falha ao clicar na pasta do certificado.")
            return False

        logger.info("Tarefa 5 executada com sucesso.")
        return True
    except Exception as e:
        logger.error(f"Erro ao executar Tarefa 5: {e}", exc_info=True)
        return False