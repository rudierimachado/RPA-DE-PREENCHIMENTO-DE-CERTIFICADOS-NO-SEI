#tarefa1.py
import pyautogui
import time
import ctypes
import logging
from selenium import webdriver
from config import Config

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False
def maximizar_janela():
    """
    Maximiza a janela ativa utilizando o atalho 'Win+Up'.
    """
    logger.debug("Maximizando a janela utilizando o atalho 'Win+Up'.")
    pyautogui.hotkey('win', 'up')

def desativar_caps_lock():
    """
    Verifica se o Caps Lock está ativado. Caso positivo, desativa-o.
    """
    if ctypes.windll.user32.GetKeyState(0x14) == 1:
        logger.debug("Caps Lock está ativado. Desativando...")
        pyautogui.press('capslock')
    else:
        logger.debug("Caps Lock já está desativado.")

def tarefa1():
    """
    Realiza a tarefa 1: efetua o login no sistema.
    
    Procedimentos:
      - Inicia o WebDriver do Firefox.
      - Acessa a URL de login.
      - Maximiza a janela e desativa o Caps Lock.
      - Limpa e preenche os campos de e-mail e senha.
      - Efetua o login e retorna o objeto driver.
    """
    logger.info("Iniciando Tarefa 1: Realizando o login no sistema.")
    
    # Inicia o WebDriver do Firefox
    driver = webdriver.Firefox()
    logger.debug("Firefox iniciado.")
    
    # Define a URL de login e a acessa
    url_login = Config.SEI_LOGIN_URL
    driver.get(url_login)
    logger.info(f"Acessando a URL: {url_login}")
    
    # Aguarda o carregamento da página
    time.sleep(2)
    
    # Maximiza a janela e garante que o Caps Lock esteja desativado
    maximizar_janela()
    desativar_caps_lock()
    
    # Limpa o campo de e-mail (pressiona backspace e seleciona todo o conteúdo)
    logger.debug("Limpando o campo de e-mail.")
    pyautogui.press('backspace')
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.2)
    pyautogui.press('backspace')
    
    # Preenche o campo de e-mail
    email = Config.LOGIN_EMAIL
    logger.info(f"Escrevendo o e-mail: {email}")
    pyautogui.write(email)
    pyautogui.press("tab")
    
    # Pequena pausa antes de preencher a senha
    time.sleep(0.5)
    
    # Preenche o campo de senha
    senha = Config.LOGIN_PASSWORD
    logger.info("Escrevendo a senha.")
    pyautogui.write(senha)
    pyautogui.press("enter")
    
    # Aguarda a conclusão do login
    time.sleep(2)
    logger.info("Login realizado com sucesso.")
    
    return driver