# tarefa3.py
import time
import pandas as pd
import json
import logging
import cv2
import numpy as np
import os
import pyautogui
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False

def wait_for_screen(driver, template_path, threshold=0.6, poll_interval=1, max_attempts=10):
    """
    Captura screenshots da tela e utiliza o OpenCV para comparar com o template informado.
    Permanece em loop até que a correspondência seja encontrada com valor acima do threshold.
    
    Se depois de 5 tentativas não encontrar, simula a atualização da página (F5).
    Se ultrapassar o número máximo de tentativas, encerra o navegador e finaliza o programa.
    """
    if not os.path.exists(template_path):
        logger.error(f"Erro: Template de imagem não encontrado em {template_path}")
        print(f"ERRO: Arquivo de imagem de template não encontrado em {template_path}")
        return False
        
    attempt_counter = 0
    
    logger.info(f"Aguardando pela tela que corresponda ao template '{template_path}'...")
    print(f"Aguardando pela tela que corresponda ao template '{template_path}'...")
    
    while True:
        try:
            # Captura a tela como PNG em bytes via Selenium
            screenshot_png = driver.get_screenshot_as_png()
            # Converte os bytes para um array do NumPy
            nparr = np.frombuffer(screenshot_png, np.uint8)
            screenshot_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Carrega a imagem modelo/template
            template_img = cv2.imread(template_path, cv2.IMREAD_COLOR)
            if template_img is None:
                logger.error(f"Erro: Não foi possível carregar a imagem template em {template_path}")
                print(f"ERRO: Não foi possível carregar a imagem template em {template_path}")
                return False
            
            # Realiza a comparação utilizando o método TM_CCOEFF_NORMED
            res = cv2.matchTemplate(screenshot_img, template_img, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)
            logger.debug(f"Verificação de imagem (tentativa {attempt_counter+1}): valor máximo da correspondência = {max_val:.2f}")
            
            if max_val >= threshold:
                logger.info(f"Tela confirmada com correspondência de {max_val:.2f} (threshold: {threshold})")
                print(f"Tela encontrada com correspondência de {max_val:.2f}")
                return True
            else:
                attempt_counter += 1
                logger.warning(f"Tela ainda não encontrada (tentativa {attempt_counter}/{max_attempts}). Valor: {max_val:.2f}, Threshold: {threshold}")
                
                if attempt_counter >= max_attempts:
                    logger.error(f"Número máximo de tentativas atingido ({max_attempts}). Encerrando operação.")
                    print(f"ERRO: Número máximo de tentativas atingido ({max_attempts}). Tela não encontrada.")
                    return False
                elif attempt_counter > 5:
                    logger.warning("Mais de 5 tentativas sem sucesso. Atualizando a página (F5) e tentando novamente...")
                    print("Atualizando a página (F5) e tentando novamente...")
                    # Simula o pressionamento da tecla F5 para atualizar a página
                    pyautogui.press('f5')
                    time.sleep(2)  # Aguarda 2 segundos para a atualização
            
            time.sleep(poll_interval)
        except Exception as e:
            logger.error(f"Erro durante a verificação da tela: {e}")
            print(f"ERRO durante a verificação da tela: {e}")
            attempt_counter += 1
            if attempt_counter >= max_attempts:
                return False
            time.sleep(poll_interval)

def click_on_image_cv2(driver, image_path, threshold=0.6, timeout=10):
    """
    Utiliza o OpenCV para localizar a imagem cujo caminho é image_path
    na captura atual do driver e, se localizada, clica no centro da área encontrada.
    
    Parâmetros:
      - driver: instância do Selenium WebDriver.
      - image_path: caminho do arquivo de imagem a ser localizado (ex: "img/certificado.PNG").
      - threshold: valor mínimo para considerar a correspondência válida.
      - timeout: tempo máximo (em segundos) para tentar localizar a imagem.
      
    Retorna True se a imagem for encontrada e clicada; caso contrário, False.
    """
    if not os.path.exists(image_path):
        logger.error(f"Arquivo de imagem não encontrado: {image_path}")
        print(f"ERRO: Arquivo de imagem não encontrado: {image_path}")
        return False
    
    end_time = time.time() + timeout
    
    logger.info(f"Procurando pela imagem '{image_path}' para clicar...")
    print(f"Procurando pela imagem '{image_path}' para clicar...")

    # Carrega a imagem template que queremos encontrar
    template = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if template is None:
        logger.error(f"Não foi possível carregar a imagem template em {image_path}")
        print(f"ERRO: Não foi possível carregar a imagem template em {image_path}")
        return False

    template_height, template_width = template.shape[:2]
    found = False
    location = None

    while time.time() < end_time and not found:
        try:
            # Captura a tela via Selenium
            screenshot_png = driver.get_screenshot_as_png()
            nparr = np.frombuffer(screenshot_png, np.uint8)
            screenshot_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            # Aplica template matching
            res = cv2.matchTemplate(screenshot_img, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
            logger.debug(f"Template matching ('{image_path}') max_val: {max_val:.2f}")

            if max_val >= threshold:
                # Define o ponto central do template encontrado
                center_x = max_loc[0] + template_width // 2
                center_y = max_loc[1] + template_height // 2
                location = (center_x, center_y)
                found = True
                break
        except Exception as e:
            logger.error(f"Erro ao tentar localizar a imagem: {e}")
            print(f"ERRO ao tentar localizar a imagem: {e}")
            time.sleep(0.5)
            continue

        time.sleep(0.5)

    if found and location:
        logger.info(f"Imagem '{image_path}' encontrada na posição {location}. Clicando...")
        print(f"Imagem '{image_path}' encontrada. Clicando...")
        # Realiza o clique na posição encontrada
        try:
            pyautogui.click(location[0], location[1])
            return True
        except Exception as e:
            logger.error(f"Erro ao clicar na posição {location}: {e}")
            print(f"ERRO ao clicar na posição {location}: {e}")
            return False
    else:
        logger.error(f"Imagem '{image_path}' não encontrada após {timeout} segundos.")
        print(f"ERRO: Imagem '{image_path}' não encontrada após {timeout} segundos.")
        return False

def tarefa3(driver, coluna_selecionada=2):
    """
    Executa a tarefa 3: preenche o campo de Especificação e o campo de Pessoa Jurídica
    com valores extraídos de um arquivo Excel.

    Parâmetros:
      - driver: instância do Selenium WebDriver.
      - coluna_selecionada: índice da coluna a ser processada (padrão=2, que é a coluna 3).

    Procedimentos:
      - Lê o caminho do arquivo Excel a partir do arquivo JSON (config_tarefa3.json).
      - Aguarda 2 segundos.
      - Lê a planilha (sem cabeçalho).
      - Extrai o valor da primeira linha (índice 0) e coluna selecionada para "Especificação".
      - Extrai o valor da linha 4 (índice 3) e da mesma coluna selecionada para "Pessoa Jurídica".
      - Aguarda até que a tela com a imagem "img/tela_dados.PNG" seja exibida (usando OpenCV).
      - Aguarda que o campo "Especificação" esteja clicável, clica nele e envia o valor extraído.
      - Após preencher, utiliza pyautogui para enviar um TAB, digitar "SC" no campo UF
        e executar a sequência: TAB, seta para a direita, TAB.
      - Seleciona o campo de Pessoa Jurídica (CNPJ) e simula a digitação do valor extraído (sem pontos, barras ou hífens).
      - Finaliza a sequência com TAB e ENTER.
      - Por último, utiliza o OpenCV para localizar e clicar na imagem "img/certificado.PNG".
    """
    logger.info(f"Iniciando Tarefa 3: Preenchimento dos campos com dados do Excel (coluna {coluna_selecionada+1}).")
    print(f"Iniciando Tarefa 3: Preenchimento dos campos com dados do Excel (coluna {coluna_selecionada+1}).")
    
    # Carrega a configuração do JSON (contendo o caminho do arquivo Excel)
    try:
        config_file = "caminho_planilha.json"
        if not os.path.exists(config_file):
            logger.error(f"Arquivo de configuração não encontrado: {config_file}")
            print(f"ERRO: Arquivo de configuração não encontrado: {config_file}")
            return False
            
        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)
        logger.info("Arquivo de configuração JSON carregado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao carregar o arquivo de configuração JSON: {e}")
        print(f"ERRO ao carregar o arquivo de configuração JSON: {e}")
        return False

    caminho_excel = config.get("excel_path")
    if not caminho_excel:
        logger.error("Caminho do Excel não encontrado no arquivo de configuração.")
        print("ERRO: Caminho do Excel não encontrado no arquivo de configuração.")
        return False
        
    logger.info(f"Caminho do Excel: {caminho_excel}")
    print(f"Usando planilha Excel: {caminho_excel}")
    
    # Aguarda 2 segundos para garantir que o sistema esteja pronto
    time.sleep(2)
    
    # Lê a planilha Excel (sem cabeçalho)
    try:
        if not os.path.exists(caminho_excel):
            logger.error(f"Arquivo Excel não encontrado: {caminho_excel}")
            print(f"ERRO: Arquivo Excel não encontrado: {caminho_excel}")
            return False
        
        # MODIFICAÇÃO: Verifica se tem aba específica definida
        sheet_name = config.get("sheet_name")  # Obtém o nome da aba, se existir
        
        if sheet_name:
            logger.info(f"Lendo dados da aba específica: {sheet_name}")
            print(f"Lendo dados da aba: {sheet_name}")
            df = pd.read_excel(caminho_excel, sheet_name=sheet_name, header=None)
        else:
            logger.info("Nenhuma aba específica definida, usando a primeira aba")
            df = pd.read_excel(caminho_excel, header=None)
            
        logger.info(f"Planilha Excel lida com sucesso. Dimensões: {df.shape}")
        print(f"Planilha Excel lida com sucesso. Total de linhas: {df.shape[0]}")
        
        # Verificação adicional: imprime o valor da primeira célula para confirmar
        if df.shape[0] > 0 and df.shape[1] > 2:
            logger.info(f"Valor de verificação (L1C3): {df.iloc[0, 2]}")
            
    except Exception as e:
        logger.error(f"Erro ao ler o arquivo Excel: {e}")
        print(f"ERRO ao ler o arquivo Excel: {e}")
        return False
    
    # Extrai o valor da primeira linha, coluna selecionada para o campo "Especificação"
    try:
        valor_especificacao = df.iloc[0, coluna_selecionada]
        if pd.isna(valor_especificacao):
            valor_especificacao = ""
        valor_especificacao = str(valor_especificacao)
        logger.info(f"Valor extraído para Especificação (Linha 1, Coluna {coluna_selecionada+1}): {valor_especificacao}")
        print(f"Valor para Especificação: {valor_especificacao}")
    except Exception as e:
        logger.error(f"Erro ao extrair o valor da célula para Especificação na coluna {coluna_selecionada+1}: {e}")
        print(f"ERRO ao extrair valor para Especificação: {e}")
        return False

    # Extrai o valor para o campo "Pessoa Jurídica" (CNPJ) na linha 4, coluna selecionada
    try:
        valor_pessoa_juridica = df.iloc[3, coluna_selecionada]
        if pd.isna(valor_pessoa_juridica):
            valor_pessoa_juridica = ""
        valor_pessoa_juridica = str(valor_pessoa_juridica)
        logger.info(f"Valor extraído para Pessoa Jurídica (Linha 4, Coluna {coluna_selecionada+1}): {valor_pessoa_juridica}")
        print(f"Valor para Pessoa Jurídica (CNPJ): {valor_pessoa_juridica}")
    except Exception as e:
        logger.error(f"Erro ao extrair o valor da célula para Pessoa Jurídica na coluna {coluna_selecionada+1}: {e}")
        print(f"ERRO ao extrair valor para Pessoa Jurídica: {e}")
        return False

    # Aguarda até que a tela com a imagem "img/tela_dados.PNG" seja exibida
    template_path = "img/tela_dados.PNG"
    if not wait_for_screen(driver, template_path, threshold=0.4):
        logger.error("Falha ao aguardar pela tela de dados.")
        print("ERRO: Falha ao aguardar pela tela de dados.")
        return False

    # Preenche o campo de Especificação
    try:
        logger.info("Aguardando campo de Especificação ficar clicável...")
        print("Aguardando campo de Especificação ficar clicável...")
        wait = WebDriverWait(driver, 10)
        campo_especificacao = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="txtEspecificacao"]')))
        logger.info("Campo de Especificação encontrado. Clicando...")
        print("Campo de Especificação encontrado. Clicando...")
        campo_especificacao.click()
    except Exception as e:
        logger.error(f"Erro ao localizar ou clicar no campo de Especificação: {e}")
        print(f"ERRO ao localizar ou clicar no campo de Especificação: {e}")
        return False

    time.sleep(1)
    try:
        logger.info(f"Enviando valor '{valor_especificacao}' para o campo Especificação...")
        print(f"Enviando valor para o campo Especificação...")
        campo_especificacao.clear()
        campo_especificacao.send_keys(valor_especificacao)
        logger.info("Valor enviado para o campo Especificação com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao enviar o valor para o campo Especificação: {e}")
        print(f"ERRO ao enviar o valor para o campo Especificação: {e}")
        try:
            # Tentativa alternativa usando pyautogui
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.3)
            pyautogui.press('delete')
            time.sleep(0.3)
            pyautogui.write(valor_especificacao)
            logger.info("Valor enviado para o campo Especificação usando método alternativo.")
            print("Valor enviado para o campo Especificação usando método alternativo.")
        except Exception as e2:
            logger.error(f"Erro também no método alternativo: {e2}")
            print(f"ERRO também no método alternativo: {e2}")
            return False

   
    pyautogui.press('tab')
    # Envia TAB e preenche o campo UF com "SC"
    # logger.info("Enviando TAB e preenchendo campo UF com 'SC'...")
    # print("Enviando TAB e preenchendo campo UF com 'SC'...")
    # time.sleep(1)
    # pyautogui.press('tab')
    # time.sleep(0.5)
    # pyautogui.write("SC", interval=0.1)
    # pyautogui.press('enter')
    # time.sleep(3)
    
    # Navegação: TAB, seta para a direita, TAB para selecionar Pessoa Jurídica
    logger.info("Executando sequência para acessar campo de Pessoa Jurídica...")
    print("Executando sequência para acessar campo de Pessoa Jurídica...")
    pyautogui.press('tab')
    time.sleep(0.5)
    pyautogui.press('right')
    time.sleep(0.5)
    
    # Preenche o campo de Pessoa Jurídica (CNPJ)
    try:
        logger.info("Localizando campo de CNPJ...")
        print("Localizando campo de CNPJ...")
        wait = WebDriverWait(driver, 10)
        campo_cnpj = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="txtCNPJ"]')))
        campo_cnpj.click()
        logger.info("Campo de CNPJ clicado com sucesso.")
        print("Campo de CNPJ clicado com sucesso.")
        
        time.sleep(1)
        
        # Remove pontos, barras e hífens do valor extraído
        valor_pessoa_juridica_limpo = valor_pessoa_juridica.replace('.', '').replace('/', '').replace('-', '')
        
        logger.info(f"Digitando CNPJ: {valor_pessoa_juridica_limpo}")
        print(f"Digitando CNPJ...")
        
        # Simula a digitação do valor caractere a caractere
        pyautogui.write(valor_pessoa_juridica_limpo, interval=0.1)
        logger.info("CNPJ digitado com sucesso.")
        print("CNPJ digitado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao interagir com o campo de Pessoa Jurídica (CNPJ): {e}")
        print(f"ERRO ao interagir com o campo de Pessoa Jurídica (CNPJ): {e}")
        return False

    # Finaliza a sequência com comandos de TAB e ENTER
    logger.info("Finalizando sequência com TAB e ENTER...")
    print("Finalizando sequência com TAB e ENTER...")
    pyautogui.press('tab')
    time.sleep(1)
    pyautogui.press('enter')
    time.sleep(0.5)
    pyautogui.press('tab')
    time.sleep(0.5)
    pyautogui.press('enter')
    time.sleep(2)

    # Após o ENTER, clica para abrir o certificado
    try:
        logger.info("Tentando clicar no elemento para abrir o certificado...")
        print("Tentando clicar no elemento para abrir o certificado...")
        wait = WebDriverWait(driver, 10)
        elemento_para_clicar = wait.until(
            EC.element_to_be_clickable((By.XPATH, '/html/body/div[1]/div/div[2]/div[3]/div[1]/fieldset[2]/form[1]/div[1]/div/div/div/label[2]'))
        )
        elemento_para_clicar.click()
        logger.info("Clique realizado com sucesso no elemento para abrir o certificado.")
        print("Clique realizado com sucesso no elemento para abrir o certificado.")
    except Exception as e:
        logger.warning(f"Erro ao clicar no elemento via Selenium: {e}")
        print("Tentando abordagem alternativa com reconhecimento de imagem...")
        
        # Fallback: tenta clicar usando reconhecimento de imagem
        image_path = "img/certificado.PNG"
        success = click_on_image_cv2(driver, image_path, threshold=0.7, timeout=15)
        
        if not success:
            logger.error("Falha nas duas tentativas de clicar no certificado.")
            print("ERRO: Falha nas duas tentativas de clicar no certificado.")
            return False
        else:
            logger.info("Certificado clicado com sucesso usando reconhecimento de imagem.")
            print("Certificado clicado com sucesso usando reconhecimento de imagem.")

    logger.info("Tarefa 3 concluída com sucesso.")
    print("Tarefa 3 concluída com sucesso.")
    return True