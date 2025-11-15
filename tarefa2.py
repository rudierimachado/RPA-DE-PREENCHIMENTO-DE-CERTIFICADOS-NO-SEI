# tarefa2.py
import time
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import pyautogui

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False

def tarefa2(driver):
    """
    Executa a tarefa 2: navegação no sistema.
    
    Procedimentos:
      - Clica no botão do menu principal.
      - Acessa o submenu desejado.
      - Realiza a interação com o campo de filtro:
           * Clica no campo (//*[@id="txtFiltro"]).
           * Digita "TFQ", aperta TAB, digita "mapa", TAB e digita "sc".
      - Rola a página até o final para garantir o carregamento de todos os itens.
      - Seleciona o item "Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado".
    """
    logger.info("Iniciando Tarefa 2: Navegação no sistema.")
    
    # Localiza e clica no botão do menu principal
    try:
        logger.info("Tentando localizar e clicar no botão do menu principal...")
        wait = WebDriverWait(driver, 10)
        botao_menu = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '/html/body/div[1]/div/div[1]/div/ul/li[5]/a/span')
        ))
        botao_menu.click()
        logger.info("Botão do menu principal clicado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao clicar no botão do menu principal: {str(e)}")
        raise e
        
    time.sleep(2)
    
    # Localiza e clica no submenu
    try:
        logger.info("Tentando localizar e clicar no submenu...")
        wait = WebDriverWait(driver, 10)
        sub_menu = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '/html/body/div[1]/div/div[1]/div/ul/li[5]/ul/li[1]/a/span')
        ))
        sub_menu.click()
        logger.info("Submenu clicado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao clicar no submenu: {str(e)}")
        raise e
    
    time.sleep(5)
    
    # Interação com o campo de filtro
    try:
        logger.info("Localizando campo de filtro...")
        wait = WebDriverWait(driver, 10)
        filtro = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//*[@id="txtFiltro"]')
        ))
        filtro.click()
        logger.info("Campo de filtro clicado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao localizar ou clicar no campo de filtro: {str(e)}")
        raise e
    
    time.sleep(1)
    
    # Preenche "TFQ"
    try:
        logger.info("Digitando 'TFQ' no campo de filtro...")
        pyautogui.write("TFQ")
        logger.info("'TFQ' digitado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao digitar 'TFQ': {str(e)}")
        raise e
    
    time.sleep(5)
    
    # Pressiona TAB utilizando pyautogui
    try:
        logger.info("Pressionando TAB após 'TFQ'...")
        pyautogui.press('tab')
        logger.info("TAB pressionado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao pressionar TAB: {str(e)}")
        raise e
    
    time.sleep(1)
    
    # Preenche "mapa"
    try:
        logger.info("Digitando 'mapa' no próximo campo de filtro...")
        pyautogui.write("mapa")
        logger.info("'mapa' digitado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao digitar 'mapa': {str(e)}")
        raise e
    
    time.sleep(7)
    
    # Pressiona TAB novamente utilizando pyautogui
    try:
        logger.info("Pressionando TAB após 'mapa'...")
        pyautogui.press('tab')
        logger.info("TAB pressionado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao pressionar TAB: {str(e)}")
        raise e
    
    # Preenche "sc"
    try:
        logger.info("Digitando 'sc' no próximo campo de filtro...")
        pyautogui.write("sc")
        logger.info("'sc' digitado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao digitar 'sc': {str(e)}")
        raise e
    
    time.sleep(3)
    
    # Rola a página até o final para garantir o carregamento de todos os itens
    try:
        logger.info("Rolando a página até o final...")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        logger.info("Rolagem para o final da página efetuada com sucesso.")
        time.sleep(2)
    except Exception as e:
        logger.error(f"Erro ao rolar a página: {str(e)}")
        raise e

    # Seleciona o item desejado na tabela
    try:
        logger.info("Tentando localizar e clicar no item 'Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado'...")
        wait = WebDriverWait(driver, 15)
        item = wait.until(EC.element_to_be_clickable(
            (By.XPATH, '//*[@id="Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado"]')
        ))
        item.click()
        logger.info("Item 'Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado' clicado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao clicar no item 'Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado': {str(e)}")
        
        # Tenta novamente com uma abordagem alternativa
        try:
            logger.info("Tentando abordagem alternativa para localizar o item...")
            items = driver.find_elements(By.TAG_NAME, 'td')
            for item in items:
                if "Tratamento Fitossanitário Quarentenário: Certificado TFQ Desdobrado" in item.text:
                    item.click()
                    logger.info("Item encontrado e clicado com abordagem alternativa.")
                    break
        except Exception as inner_e:
            logger.error(f"Erro também na abordagem alternativa: {str(inner_e)}")
            raise e

    logger.info("Tarefa 2 concluída: Navegação realizada com sucesso.")