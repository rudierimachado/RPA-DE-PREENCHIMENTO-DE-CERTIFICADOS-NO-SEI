import time
import pyautogui
import logging
import cv2
import numpy as np
import os
import pandas as pd
import json
from verifica_erro import verificar_popup_erro
from config import Config

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False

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
        sheet_name = config.get("sheet_name")  # Obtém nome da aba
        
        if not caminho_excel or not os.path.exists(caminho_excel):
            logger.error(f"Arquivo Excel não encontrado: {caminho_excel}")
            return ""
            
        # Lê a aba específica, se definida
        if sheet_name:
            logger.info(f"Lendo certificado da aba: {sheet_name}")
            df = pd.read_excel(caminho_excel, sheet_name=sheet_name, header=None)
        else:
            logger.info("Lendo certificado da aba padrão")
            df = pd.read_excel(caminho_excel, header=None)
            
        valor_certificado = df.iloc[31, coluna_selecionada]
        numero_certificado = extrair_numero_certificado(valor_certificado)
        logger.info(f"Número do certificado extraído: {numero_certificado}")
        return numero_certificado
    except Exception as e:
        logger.error(f"Erro ao obter número do certificado: {e}")
        return ""

def localizar_com_cv2(template_path, threshold=0.6, region=None, intervalo=0.5, timeout=30):
    """
    Tira capturas de tela em loop e localiza a imagem template com OpenCV.
    Retorna as coordenadas do centro da correspondência quando encontrada.
    """
    start = time.time()
    template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
    if template is None:
        raise FileNotFoundError(f"Template não encontrado: {template_path}")
    h, w = template.shape

    while True:
        # Tempo limite
        if time.time() - start > timeout:
            raise TimeoutError(f"Não foi possível localizar {template_path} em {timeout}s")

        # Captura de tela e conversão para grayscale
        screenshot = pyautogui.screenshot(region=region)
        img = cv2.cvtColor(np.array(screenshot), cv2.COLOR_BGR2GRAY)

        # Matching
        res = cv2.matchTemplate(img, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

        if max_val >= threshold:
            # Coordenadas do centro da área encontrada
            center_x = max_loc[0] + w // 2
            center_y = max_loc[1] + h // 2
            logger.info(f"Template encontrado em ({center_x}, {center_y}) com confiança {max_val:.2f}")
            return center_x, center_y

        time.sleep(intervalo)

def tarefa6(driver=None):
    """
    Executa a Tarefa 6:
      - Aguarda até localizar a imagem img/excel.PNG usando OpenCV;
      - Ao encontrar, faz duplo clique na posição central da imagem;
      - Em seguida, pressiona TAB e seta para baixo.
      - Digita "Rohden-" seguido do número do certificado extraído
      - Pressiona TAB e ESPAÇO para marcar o campo "nato-digital"
      - Pressiona TAB e ENTER para clicar no campo "adicionar"
      - Clica no botão "Peticionar" para submeter o documento
      - Após clicar em Peticionar, localiza o campo "cargo.PNG", clica nele,
        digita "Responsável Tecnico", pressiona TAB, digita a senha "Rohden1*"
      - Clica no botão "assinar.PNG" para finalizar o processo
      - Verifica se há pop-up de erro (erro_popup.png ou erro.png)
    """
    logger.info("Iniciando Tarefa 6: localização de excel.PNG")
    try:
        img_path = os.path.join('img', 'excel.PNG')
        x, y = localizar_com_cv2(img_path)

        # Realiza duplo clique
        pyautogui.doubleClick(x, y)
        time.sleep(1)
        logger.info("certificado selecionado com sucesso")

        # Pressiona TAB e seta para baixo
        pyautogui.press('tab')
        time.sleep(0.2)               # pequena pausa para garantir que a tecla seja processada
        pyautogui.press('down')
        time.sleep(0.2)
        
        # Obtém o número do certificado
        col = json.load(open("caminho_planilha.json", encoding="utf-8")).get("coluna_selecionada", 2)
        numero_certificado = obter_numero_certificado(col)
        
        # Digita "Rohden-" + número do certificado   
        texto_para_digitar = f"Rohden-{numero_certificado}"
        logger.info(f"Digitando: {texto_para_digitar}")
        pyautogui.write(texto_para_digitar)
        time.sleep(0.5)
        
        # Log de sucesso
        logger.info(f"Texto '{texto_para_digitar}' digitado com sucesso")
        
        # Pressiona TAB e ESPAÇO para marcar o campo "nato-digital"
        logger.info("Pressionando TAB para ir para o campo 'nato-digital'")
        pyautogui.press('tab')
        time.sleep(0.3)  # Pausa para garantir que o campo receba o foco
        
        logger.info("Pressionando ESPAÇO para marcar o campo 'nato-digital'")
        pyautogui.press('space')
        time.sleep(0.3)  # Pausa para garantir que a ação seja processada
        
        # Pressiona TAB e ENTER para clicar no campo "adicionar"
        logger.info("Pressionando TAB para ir para o botão 'adicionar'")
        pyautogui.press('tab')
        time.sleep(0.3)  # Pausa para garantir que o botão receba o foco
        
        logger.info("Pressionando ENTER para clicar no botão 'adicionar'")
        pyautogui.press('enter')
        time.sleep(2.0)  # Pausa maior para permitir que o sistema processe a adição

        logger.info("Sequência de teclas completa executada com sucesso")
        
        # Clica no botão "Peticionar"
        if driver:
            try:
                from selenium.webdriver.common.by import By
                from selenium.webdriver.support.ui import WebDriverWait
                from selenium.webdriver.support import expected_conditions as EC
                
                logger.info("Localizando e clicando no botão 'Peticionar'")
                # Aguarda até que o botão esteja clicável
                peticionar_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, '//*[@id="Peticionar"]'))
                )
                # Clica no botão
                peticionar_button.click()
                logger.info("Botão 'Peticionar' clicado com sucesso")
                
            except Exception as e:
                logger.error(f"Erro ao clicar no botão 'Peticionar': {str(e)}")
                
        else:
            logger.warning("Driver não disponível. Tentando localizar e clicar na imagem 'Peticionar' usando OpenCV")
            try:
                # Tenta localizar o botão Peticionar usando OpenCV
                peticionar_path = os.path.join('img', 'peticionar.PNG')
                if os.path.exists(peticionar_path):
                    x_pet, y_pet = localizar_com_cv2(peticionar_path)
                    pyautogui.click(x_pet, y_pet)
                    logger.info("Botão 'Peticionar' clicado com sucesso usando OpenCV")
                else:
                    logger.warning(f"Imagem '{peticionar_path}' não encontrada")
            except Exception as e:
                logger.error(f"Erro ao localizar botão 'Peticionar' via OpenCV: {str(e)}")
        
        # Aguarda após clicar em "Peticionar"
        logger.info("Aguardando 2 segundos após clicar em 'Peticionar'")
        time.sleep(2)
        
        # Localiza e clica no campo "cargo.PNG"
        logger.info("Localizando o campo 'cargo.PNG'")
        cargo_path = os.path.join('img', 'cargo.PNG')
        x_cargo, y_cargo = localizar_com_cv2(cargo_path, timeout=15)
        
        # Clica no campo cargo
        pyautogui.click(x_cargo, y_cargo)
        logger.info(f"Campo 'cargo.PNG' encontrado e clicado em ({x_cargo}, {y_cargo})")
        time.sleep(0.5)
        
        # Pressiona TAB para ir ao campo de texto
        logger.info("Pressionando TAB para acessar o campo de texto")
        pyautogui.press('tab')
        time.sleep(0.3)
        
        # Digita "Responsável Tecnico"
        logger.info(f"Digitando '{Config.RESPONSIBLE_TITLE}'")
        pyautogui.write(Config.RESPONSIBLE_TITLE)
        time.sleep(0.5)
        
        # Pressiona TAB novamente
        logger.info("Pressionando TAB novamente")
        pyautogui.press('tab')
        time.sleep(0.3)
        
        # Digita a senha
        logger.info("Digitando a senha")
        pyautogui.write(Config.DIGITAL_SIGNATURE_PASSWORD)
        time.sleep(0.5)
        
        # Assinar
        assinar_path = os.path.join('img', 'assinar.PNG')
        x_assinar, y_assinar = localizar_com_cv2(assinar_path, timeout=10)
        pyautogui.click(x_assinar, y_assinar)
        logger.info("Botão 'assinar.PNG' clicado com sucesso")
        time.sleep(90)
        
        # Verifica se há pop-up de erro (erro_popup.png ou erro.png)
        logger.info("Verificando presença de pop-up de erro após assinatura")
        erro_detected = False
        if verificar_popup_erro():  # Verifica erro_popup.png
            logger.error("Pop-up de erro 'erro_popup.png' detectado após clicar em 'assinar.PNG'")
            erro_detected = True
        else:
            # Verifica erro.png
            erro_img_path = os.path.join('img', 'erro.png')
            if os.path.exists(erro_img_path):
                try:
                    location = pyautogui.locateOnScreen(erro_img_path, confidence=0.8)
                    if location:
                        logger.error(f"Pop-up de erro 'erro.png' detectado em: {location}")
                        erro_detected = True
                    else:
                        logger.info("Nenhum pop-up de erro 'erro.png' detectado")
                except Exception as e:
                    logger.debug(f"Exceção ao verificar 'erro.png' (normal se a imagem não estiver presente): {e}")
            else:
                logger.warning(f"Imagem 'erro.png' não encontrada no caminho: {erro_img_path}")

        if erro_detected:
            logger.error("Erro detectado durante a tarefa 6. Marcando como ERRO.")
            return False

        logger.info("Tarefa 6 finalizada com sucesso")
        return True

    except Exception as e:
        logger.error(f"Erro ao executar Tarefa 6: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    tarefa6()