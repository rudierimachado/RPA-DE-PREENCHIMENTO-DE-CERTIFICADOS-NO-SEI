# verifica_erro.py
import pyautogui
import os
import logging
import time

# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False

def verificar_popup_erro(confidence=0.8):
    """
    Verifica se uma imagem de pop-up de erro conhecida está visível na tela.
    
    Parâmetros:
      - confidence: Nível de confiança para a localização da imagem.
      
    Retorna:
      - True se o pop-up de erro for encontrado, False caso contrário.
    """
    # O caminho para a imagem de erro que você criou no Passo 1
    erro_img_path = os.path.join('img', 'erro_popup.png')
    
    if not os.path.exists(erro_img_path):
        # Se a imagem de template não existir, não há como verificar.
        return False
        
    try:
        # Tenta localizar a imagem do pop-up de erro na tela
        location = pyautogui.locateOnScreen(erro_img_path, confidence=confidence)
        
        if location:
            logger.error(f"!!! POP-UP DE ERRO DETECTADO !!! Imagem '{erro_img_path}' encontrada em: {location}")
            print(f"!!! ERRO DETECTADO: Pop-up de erro encontrado na tela.")
            return True
            
    except Exception as e:
        # A biblioteca pode lançar uma exceção se a imagem não for encontrada em alguns sistemas
        logger.debug(f"Exceção ao tentar localizar a imagem de erro (normal se a imagem não estiver presente): {e}")

    # Se a imagem não for encontrada, retorna False
    return False