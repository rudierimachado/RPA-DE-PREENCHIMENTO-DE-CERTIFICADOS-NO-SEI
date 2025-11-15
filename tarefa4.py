import time
import pandas as pd
import json
import logging
import os
import pyautogui
import numpy as np
from PIL import Image
import io
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False

def digitar_texto_com_especiais(texto):
    """
    Digita texto tratando caracteres especiais de forma mais cuidadosa.
    """
    caracteres_especiais = {'é', 'ã', 'ç', '°', 'á', 'í', 'ó', 'ú', 'ê', 'â', 'ô', 'õ', 'ü'}
    
    logger.info(f"Iniciando digitação de: '{texto}'")
    
    for i, char in enumerate(texto):
        try:
            if char in caracteres_especiais:
                logger.debug(f"Digitando caractere especial '{char}' na posição {i}")
                pyautogui.write(char)
                time.sleep(0.2)
            else:
                pyautogui.write(char)
                time.sleep(0.02)
        except Exception as e:
            logger.warning(f"Erro ao digitar caractere '{char}' na posição {i}: {e}")
            continue
    
    logger.info(f"Digitação concluída: '{texto}'")

def ajustar_zoom_pagina(percentual_desejado=80):
    """
    Ajusta o zoom da página usando o atalho Ctrl + "-" para diminuir o zoom.
    """
    logger.info(f"Ajustando zoom para aproximadamente {percentual_desejado}%")
    
    try:
        pyautogui.hotkey('ctrl', '0')
        time.sleep(0.5)
        
        num_cliques = (100 - percentual_desejado) // 10
        
        for _ in range(num_cliques):
            pyautogui.hotkey('ctrl', '-')
            time.sleep(0.2)
            
        logger.info(f"Zoom ajustado: aplicado Ctrl+- {num_cliques} vezes")
        return True
    except Exception as e:
        logger.error(f"Erro ao ajustar zoom: {str(e)}")
        return False

def extrair_numero_certificado(valor):
    """
    Extrai o número do certificado após o hífen.
    """
    if pd.isna(valor) or valor is None:
        return ""
    valor_str = str(valor)
    if " - " in valor_str:
        return valor_str.split(" - ")[1].strip()
    return valor_str

def preencher_campo(campo, df, coluna_selecionada, ultima_posicao=(0, 0), driver=None):
    """
    Localiza e preenche um campo específico usando busca por imagem e COLANDO dados.
    """
    imagem = campo["imagem"]
    linha = campo["linha"]
    descricao = campo["descricao"]
    
    logger.info(f"Processando {descricao} (imagem: {imagem}, linha: {linha+1})")
    
    try:
        valor_coluna2 = df.iloc[linha, 1]
        if pd.isna(valor_coluna2) or valor_coluna2 is None:
            logger.warning(f"Valor da coluna 2 para {descricao} é NaN ou None. Usando string vazia.")
            valor_coluna2 = ""
        else:
            valor_coluna2 = str(valor_coluna2)
    except Exception as e:
        logger.error(f"Erro ao obter valor da coluna 2 para {descricao}: {str(e)}")
        return False, (0, 0)
    
    try:
        valor_coluna_selecionada = df.iloc[linha, coluna_selecionada]
        if pd.isna(valor_coluna_selecionada) or valor_coluna_selecionada is None:
            logger.warning(f"Valor da coluna {coluna_selecionada+1} para {descricao} é NaN ou None. Usando string vazia.")
            valor_coluna_selecionada = ""
        else:
            valor_coluna_selecionada = str(valor_coluna_selecionada)
    except Exception as e:
        logger.error(f"Erro ao obter valor da coluna {coluna_selecionada+1} para {descricao}: {str(e)}")
        return False, (0, 0)
    
    if valor_coluna2 == "" and valor_coluna_selecionada == "":
        logger.info(f"Ambos os valores para {descricao} estão vazios. Pulando este campo.")
        return True, (0, 0)
    
    screen_width, screen_height = pyautogui.size()
    
    posicao_encontrada = (0, 0)
    sucesso = False
    
    if ultima_posicao[0] > 0 and ultima_posicao[1] > 0:
        x_atual, y_atual = ultima_posicao
        margem_y = 30
        
        regiao_lado = (x_atual + 50, max(0, y_atual - margem_y), 
                       screen_width - x_atual - 50, margem_y * 2)
        
        logger.debug(f"Buscando {descricao} ao lado da última posição")
        sucesso, posicao_encontrada = localizar_e_clicar_imagem(imagem, regiao=regiao_lado)
        
        if not sucesso:
            regiao_abaixo = (0, y_atual + 5, screen_width, screen_height - y_atual - 5)
            logger.debug(f"Buscando {descricao} abaixo da última posição")
            sucesso, posicao_encontrada = localizar_e_clicar_imagem(imagem, regiao=regiao_abaixo)
    
    if not sucesso:
        logger.info(f"Fazendo busca completa na tela para {descricao}")
        sucesso, posicao_encontrada = localizar_e_clicar_imagem(imagem)
        
        if not sucesso:
            logger.error(f"Não foi possível localizar o campo {descricao}.")
            return False, (0, 0)
    
    pyautogui.press('end')
    time.sleep(0.5)
    
    texto_completo = valor_coluna2 + valor_coluna_selecionada
    
    logger.info(f"Valores extraídos para {descricao}:")
    logger.info(f"  - Coluna 2: '{valor_coluna2}'")
    logger.info(f"  - Coluna {coluna_selecionada+1}: '{valor_coluna_selecionada}'")
    logger.info(f"  - Texto completo: '{texto_completo}'")
    
    # MODIFICAÇÃO: COLAR em vez de digitar
    try:
        import pyperclip
        pyperclip.copy(texto_completo)
        logger.info(f"Texto copiado para clipboard: '{texto_completo}'")
        pyautogui.hotkey('ctrl', 'v')
        logger.info(f"Texto colado em {descricao}")
        time.sleep(0.5)
    except ImportError:
        logger.warning("pyperclip não disponível, usando digitação como fallback")
        digitar_texto_com_especiais(texto_completo)
    except Exception as e:
        logger.warning(f"Erro ao colar, usando digitação como fallback: {e}")
        digitar_texto_com_especiais(texto_completo)
    
    return True, posicao_encontrada

def carregar_dados_excel(coluna_selecionada):
    """
    Carrega os dados da planilha Excel com melhor tratamento de caracteres especiais.
    """
    try:
        with open("caminho_planilha.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        caminho_excel = config["excel_path"]
        sheet_name = config.get("sheet_name")
        
        if not caminho_excel or not os.path.exists(caminho_excel):
            logger.error(f"Arquivo Excel não encontrado: {caminho_excel}")
            return None
        
        if sheet_name:
            logger.info(f"Caminho do Excel: {caminho_excel}, Aba: {sheet_name}")
            df = pd.read_excel(
                caminho_excel, 
                sheet_name=sheet_name, 
                header=None, 
                engine='openpyxl', 
                dtype=str,
                keep_default_na=False,
                na_values=[]
            )
        else:
            logger.info(f"Caminho do Excel: {caminho_excel}, usando aba padrão")
            df = pd.read_excel(
                caminho_excel, 
                header=None, 
                engine='openpyxl', 
                dtype=str,
                keep_default_na=False,
                na_values=[]
            )
        
        logger.debug(f"Planilha Excel lida com sucesso. Dimensões: {df.shape}")
        
        # LOGS ESPECÍFICOS PARA DEBUG DOS CAMPOS PROBLEMÁTICOS (3.10 e 3.15)
        if df.shape[0] > 25 and coluna_selecionada < df.shape[1]:
            try:
                valor_3_10_col2 = df.iloc[25, 1] if df.shape[1] > 1 else ""
                valor_3_10_col_sel = df.iloc[25, coluna_selecionada]
                logger.info(f"DEBUG Campo 3.10 (linha 26):")
                logger.info(f"  - Coluna 2: '{valor_3_10_col2}'")
                logger.info(f"  - Coluna {coluna_selecionada+1}: '{valor_3_10_col_sel}'")
                
                texto_completo_3_10 = str(valor_3_10_col2) + str(valor_3_10_col_sel)
                if 'é' in texto_completo_3_10 or '°' in texto_completo_3_10:
                    logger.info(f"  - Caracteres especiais detectados no campo 3.10: '{texto_completo_3_10}'")
            except Exception as e:
                logger.warning(f"Erro ao ler campo 3.10: {e}")
                
        if df.shape[0] > 30 and coluna_selecionada < df.shape[1]:
            try:
                valor_3_15_col2 = df.iloc[30, 1] if df.shape[1] > 1 else ""
                valor_3_15_col_sel = df.iloc[30, coluna_selecionada]
                logger.info(f"DEBUG Campo 3.15 (linha 31):")
                logger.info(f"  - Coluna 2: '{valor_3_15_col2}'")
                logger.info(f"  - Coluna {coluna_selecionada+1}: '{valor_3_15_col_sel}'")
                
                texto_completo_3_15 = str(valor_3_15_col2) + str(valor_3_15_col_sel)
                if '°' in texto_completo_3_15:
                    logger.info(f"  - Caractere especial '°' detectado no campo 3.15: '{texto_completo_3_15}'")
            except Exception as e:
                logger.warning(f"Erro ao ler campo 3.15: {e}")
        
        if df.shape[0] > 0 and df.shape[1] > 2:
            logger.info(f"Valor de verificação (L1,C3): '{df.iloc[0, 2]}'")
            
        return df
    except Exception as e:
        logger.error(f"Erro ao carregar dados do Excel: {str(e)}", exc_info=True)
        return None

def verificar_recursos_disponiveis():
    """
    Verifica os recursos disponíveis, como arquivos de imagem.
    """
    img_dir = "img/certificado"
    if os.path.exists(img_dir):
        logger.info(f"Arquivos na pasta {img_dir}: {os.listdir(img_dir)}")
    else:
        logger.warning(f"Pasta {img_dir} não encontrada!")

def localizar_e_clicar_imagem_persistente(image_path, regiao=None, confidence=0.7, timeout=20):
    """
    Versão persistente da função localizar_e_clicar_imagem.
    """
    if not os.path.exists(image_path):
        logger.warning(f"Arquivo de imagem não encontrado: {image_path}")
        return False, (0, 0)
    
    logger.info(f"Tentando localizar a imagem persistentemente: {image_path}")
    
    end_time = time.time() + timeout
    
    while time.time() < end_time:
        try:
            if regiao:
                location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, region=regiao)
            else:
                location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
            
            if location:
                x, y = location
                logger.info(f"Imagem '{image_path}' encontrada em ({x}, {y})")
                pyautogui.click(x, y)
                time.sleep(1)
                return True, (x, y)
        except Exception as e:
            logger.warning(f"Erro ao localizar '{image_path}': {str(e)}")
        
        time.sleep(0.5)
    
    logger.warning(f"Imagem '{image_path}' não encontrada após {timeout} segundos")
    return False, (0, 0)

def localizar_e_clicar_imagem(image_path, regiao=None, confidence=0.6, timeout=10):
    """
    Localiza e clica em uma imagem usando PyAutoGUI.
    """
    if not os.path.exists(image_path):
        logger.warning(f"Arquivo de imagem não encontrado: {image_path}")
        return False, (0, 0)
    
    try:
        if regiao:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, region=regiao)
        else:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
        
        if location:
            x, y = location
            logger.debug(f"Imagem '{image_path}' encontrada em ({x}, {y})")
            pyautogui.click(x, y)
            time.sleep(0.5)
            return True, (x, y)
    except Exception as e:
        logger.debug(f"Erro ao localizar '{image_path}': {str(e)}")
    
    return False, (0, 0)

def tarefa4(driver, coluna_selecionada):
    """
    Executa a tarefa 4: Processa os dados da coluna selecionada para os campos adicionais.
    HÍBRIDO: Busca por imagem até campo 3.6 (COLANDO dados), navegação por teclado a partir do 3.7 (seta DIREITA).
    """
    logger.info(f"Iniciando Tarefa 4: Processamento de dados adicionais da coluna {coluna_selecionada+1}.")
    
    pyautogui.PAUSE = 0.1
    pyautogui.FAILSAFE = False
    
    # Carrega os dados da planilha
    df = carregar_dados_excel(coluna_selecionada)
    if df is None:
        logger.error("Falha ao carregar dados do Excel. Abortando Tarefa 4.")
        return False
    
    # Verifica os recursos disponíveis
    verificar_recursos_disponiveis()
    
    # Localiza o template principal e clica nele
    template_path = "img/certificado/templte preencher.PNG"
    if not localizar_e_clicar_imagem_persistente(template_path)[0]:
        logger.error("Não foi possível encontrar o template principal.")
        return False
    
    # Aguarda o formulário abrir
    time.sleep(2)
    
    # Ajusta o zoom para 80%
    ajustar_zoom_pagina(80)

    # digitar em ingles o titulo
    logger.info("Localizando e clicando no campo 'TERMICO'.")
    termico_path = "img/TERMICO.PNG"
    if localizar_e_clicar_imagem(termico_path)[0]:
        pyautogui.press('END')
        time.sleep(0.5)
        pyautogui.press('enter')
        digitar_texto_com_especiais("SEGMENTED HEAT TREATMENT CERTIFICATE")
        logger.info("Texto 'SEGMENTED HEAT TREATMENT CERTIFICATE' inserido.")
    else:
        logger.warning("Campo 'TERMICO' não encontrado. Continuando a execução.")

    # Localiza e preenche o campo "tratamento"
    logger.info("Localizando e clicando no campo 'tratamento'.")
    tratamento_path = "img/certificado/tratamento.PNG"
    if not localizar_e_clicar_imagem(tratamento_path)[0]:
        logger.warning("Não foi possível encontrar o campo 'tratamento'. Continuando mesmo assim.")
    else:
        pyautogui.press('end')
        time.sleep(0.3)
        
        try:
            certificado_desdobrado = df.iloc[0, coluna_selecionada]
            if pd.isna(certificado_desdobrado) or certificado_desdobrado is None:
                certificado_desdobrado = ""
            else:
                certificado_desdobrado = str(certificado_desdobrado)
                
            digitar_texto_com_especiais(certificado_desdobrado)
            logger.info(f"Valor inserido no campo 'tratamento': '{certificado_desdobrado}'")
            
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(0.5)
            texto_adicional = f"Segmented Heat Treatment Certificate Number: {certificado_desdobrado}"
            digitar_texto_com_especiais(texto_adicional)
            logger.info(f"Texto adicional inserido após 'tratamento': '{texto_adicional}'")
            
        except Exception as e:
            logger.error(f"Erro ao obter ou inserir valor para o campo 'tratamento': {str(e)}", exc_info=True)

    # Localiza e preenche o campo "numero_certificado"
    logger.info("Localizando e preenchendo o campo 'numero_certificado'")
    numeropa_path = "img/certificado/numeropa.PNG"
    if not localizar_e_clicar_imagem(numeropa_path)[0]:
        logger.warning("Não foi possível encontrar o campo 'numero_certificado'. Continuando mesmo assim.")
    else:
        pyautogui.press('end')
        time.sleep(0.3)
        
        try:
            indice_certificado = 31
            linhas, colunas = df.shape
            if indice_certificado >= linhas:
                indice_certificado = 29
                
            valor_certificado = df.iloc[indice_certificado, coluna_selecionada]
            
            if pd.isna(valor_certificado) or valor_certificado is None:
                numero_certificado = ""
            else:
                numero_certificado = extrair_numero_certificado(valor_certificado)
                
            digitar_texto_com_especiais(str(numero_certificado))
            logger.info(f"Valor inserido no campo 'numero_certificado': '{numero_certificado}'")
            
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(0.5)
            texto_adicional = f"Original Phytosanitary Treatment Certificate Process Number for Quarantine Purposes: {numero_certificado}"
            digitar_texto_com_especiais(texto_adicional)
            logger.info(f"Texto adicional inserido após 'numero_certificado': '{texto_adicional}'")
            
        except Exception as e:
            logger.error(f"Erro ao obter ou inserir valor do certificado: {str(e)}", exc_info=True)
    
    # Define todos os campos até 3.6 (COM BUSCA POR IMAGEM E COLAGEM)
    campos = [
        # Seção 1
        {"imagem": "img/certificado/1.PNG", "linha": 1, "descricao": "Cabeçalho Seção 1"},
        {"imagem": "img/certificado/1.1.PNG", "linha": 2, "descricao": "Campo 1.1"},
        {"imagem": "img/certificado/1.2.PNG", "linha": 3, "descricao": "Campo 1.2"},
        {"imagem": "img/certificado/1.3.PNG", "linha": 4, "descricao": "Campo 1.3"},
        {"imagem": "img/certificado/1.4.PNG", "linha": 5, "descricao": "Campo 1.4"},
        {"imagem": "img/certificado/1.5.PNG", "linha": 6, "descricao": "Campo 1.5"},
        {"imagem": "img/certificado/1.6.PNG", "linha": 7, "descricao": "Campo 1.6"},
        {"imagem": "img/certificado/1.7.PNG", "linha": 8, "descricao": "Campo 1.7"},
        
        # Seção 2
        {"imagem": "img/certificado/2.PNG", "linha": 9, "descricao": "Cabeçalho Seção 2"},
        {"imagem": "img/certificado/2.1.PNG", "linha": 10, "descricao": "Campo 2.1"},
        {"imagem": "img/certificado/2.2.PNG", "linha": 11, "descricao": "Campo 2.2"},
        {"imagem": "img/certificado/2.3.PNG", "linha": 12, "descricao": "Campo 2.3"},
        {"imagem": "img/certificado/2.4.PNG", "linha": 13, "descricao": "Campo 2.4"},
        {"imagem": "img/certificado/2.5.PNG", "linha": 14, "descricao": "Campo 2.5"},
        
        # Seção 3 - até 3.6 usa imagem
        {"imagem": "img/certificado/3.PNG", "linha": 15, "descricao": "Cabeçalho Seção 3"},
        {"imagem": "img/certificado/3.1.PNG", "linha": 16, "descricao": "Campo 3.1"},
        {"imagem": "img/certificado/3.2.PNG", "linha": 17, "descricao": "Campo 3.2"},
        {"imagem": "img/certificado/3.3.PNG", "linha": 18, "descricao": "Campo 3.3"},
        {"imagem": "img/certificado/3.4.PNG", "linha": 19, "descricao": "Campo 3.4"},
        {"imagem": "img/certificado/3.5.PNG", "linha": 20, "descricao": "Campo 3.5"},
        {"imagem": "img/certificado/3.6.PNG", "linha": 21, "descricao": "Campo 3.6"}  # ÚLTIMO COM IMAGEM
    ]
    
    # Campos que serão processados APENAS por teclado (a partir do 3.7) COM SETA DIREITA
    campos_teclado = [
        {"linha": 22, "descricao": "Campo 3.7"},
        {"linha": 23, "descricao": "Campo 3.8"},
        {"linha": 24, "descricao": "Campo 3.9"},
        {"linha": 25, "descricao": "Campo 3.10"},
        {"linha": 26, "descricao": "Campo 3.11"},
        {"linha": 27, "descricao": "Campo 3.12"},
        {"linha": 28, "descricao": "Campo 3.13"},
        {"linha": 29, "descricao": "Campo 3.14"},
        {"linha": 30, "descricao": "Campo 3.15"},
        {"linha": 32, "descricao": "Cabeçalho Seção 4"},
        {"linha": 33, "descricao": "Campo 4.1"}
    ]
    
    ultima_posicao = (0, 0)
    
    # FASE 1: Processamento com busca por imagem até 3.6 (COLANDO dados)
    logger.info("=== FASE 1: Processando campos até 3.6 com busca por imagem E COLAGEM ===")
    for i, campo in enumerate(campos):
        logger.info(f"Processando campo {i+1} de {len(campos)}: {campo['descricao']}")
        
        sucesso, nova_posicao = preencher_campo(campo, df, coluna_selecionada, ultima_posicao, driver)
        
        if sucesso and nova_posicao[0] > 0 and nova_posicao[1] > 0:
            ultima_posicao = nova_posicao
        elif not sucesso:
            logger.warning(f"Falha ao preencher {campo['descricao']}")
        
        time.sleep(0.3)

    # FASE 2: Processamento apenas por teclado (a partir do 3.7) COM SETA DIREITA
    logger.info("=== FASE 2: Navegação por teclado a partir do campo 3.7 COM SETA DIREITA ===")
    logger.info("MUDANDO ESTRATÉGIA: Sem busca por imagem, apenas setas para DIREITA e END")

    for i, campo in enumerate(campos_teclado):
        linha = campo["linha"]
        descricao = campo["descricao"]
        
        logger.info(f"Processando por TECLADO {i+1}/{len(campos_teclado)}: {descricao}")
        
        # Navega para o próximo campo com seta para DIREITA
        pyautogui.press('right')
        time.sleep(0.5)
        
        # Vai para final do campo
        pyautogui.press('end')
        time.sleep(0.5)
        
        # Extrai dados e preenche
        try:
            valor_coluna2 = ""
            valor_coluna_selecionada = ""
            
            if df.shape[1] > 1 and df.shape[0] > linha:
                val2 = df.iloc[linha, 1]
                if not (pd.isna(val2) or val2 is None):
                    valor_coluna2 = str(val2)
            
            if df.shape[1] > coluna_selecionada and df.shape[0] > linha:
                val_sel = df.iloc[linha, coluna_selecionada]
                if not (pd.isna(val_sel) or val_sel is None):
                    valor_coluna_selecionada = str(val_sel)
            
            texto_completo = valor_coluna2 + valor_coluna_selecionada
            
            if texto_completo.strip():
                logger.info(f"  Colando por TECLADO: '{texto_completo}'")
                # USAR COLAGEM também na Fase 2 para preservar caracteres especiais
                try:
                    import pyperclip
                    pyperclip.copy(texto_completo)
                    logger.info(f"Texto copiado para clipboard (Fase 2): '{texto_completo}'")
                    pyautogui.hotkey('ctrl', 'v')
                    logger.info(f"Texto colado na Fase 2: {descricao}")
                    time.sleep(0.3)
                except ImportError:
                    logger.warning("pyperclip não disponível na Fase 2, usando digitação")
                    digitar_texto_com_especiais(texto_completo)
                except Exception as e:
                    logger.warning(f"Erro ao colar na Fase 2, usando digitação: {e}")
                    digitar_texto_com_especiais(texto_completo)
            else:
                logger.info(f"  Campo vazio: {descricao}")
                
        except Exception as e:
            logger.error(f"Erro ao processar {descricao} por teclado: {e}")
        
        time.sleep(0.3)
    
    # Salvar e fechar
    logger.info("Todos os valores inseridos. Clicando em 'salvar.PNG'...")
    sucesso_salvar, pos_salvar = localizar_e_clicar_imagem("img/certificado/salvar.PNG")
    if not sucesso_salvar:
        logger.warning("Não foi possível localizar ou clicar em 'salvar.PNG'.")
    
    time.sleep(1)
    
    logger.info("Clicando em 'fechar.PNG'...")
    sucesso_fechar, pos_fechar = localizar_e_clicar_imagem("img/certificado/fechar.PNG")
    if not sucesso_fechar:
        logger.warning("Não foi possível localizar ou clicar em 'fechar.PNG'.")
    
    logger.info("Tarefa 4 concluída com sucesso.")
    return True