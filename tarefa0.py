#tarefe0.py
import json
import logging
import os
import pyautogui
# Configuração do logger para este módulo
logger = logging.getLogger(__name__)
pyautogui.FAILSAFE = False
def tarefa0():
    """
    Executa a tarefa 0: Define qual coluna da planilha será processada automaticamente.
    
    Procedimentos:
      - Verifica se existe o arquivo "coluna.txt"
      - Se não existir ou estiver vazio, começa na coluna 3 (índice 2)
      - Se existir e tiver um número (ex: 3), vai para a próxima coluna (4, índice 3)
      - NÃO atualiza o arquivo "coluna.txt" - isso será feito por outra tarefa no futuro
      
    Retorna:
      - O índice da coluna selecionada.
    """
    logger.info("Iniciando Tarefa 0: Definição automática da coluna a ser processada.")
    
    # Carregar configuração existente
    try:
        with open("caminho_planilha.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        logger.debug("Arquivo de configuração carregado com sucesso.")
    except Exception as e:
        logger.error("Erro ao carregar o arquivo de configuração.", exc_info=True)
        config = {}
    
    # Verificar o arquivo coluna.txt
    arquivo_coluna = "coluna.txt"
    
    if not os.path.exists(arquivo_coluna) or os.path.getsize(arquivo_coluna) == 0:
        # Se o arquivo não existir ou estiver vazio, começa com a coluna 3 (índice 2)
        coluna = 2
        logger.info(f"Arquivo {arquivo_coluna} não existe ou está vazio. Usando coluna padrão: 3 (índice {coluna}).")
    else:
        # Se o arquivo existir, lê o valor e vai para a próxima coluna
        try:
            with open(arquivo_coluna, "r") as f:
                ultima_coluna = int(f.read().strip())
                coluna = ultima_coluna  # Mantém o mesmo formato do valor lido (número da coluna)
            
            # Incrementa para a próxima coluna (convertendo para índice)
            coluna_indice = coluna - 1  # Converte para índice 0-based
            proxima_coluna_indice = coluna_indice + 1
            proxima_coluna = proxima_coluna_indice + 1  # Converte de volta para número da coluna
            
            coluna = proxima_coluna_indice  # Usa o índice para processamento
            logger.info(f"Última coluna processada: {ultima_coluna}. Avançando para a coluna: {proxima_coluna} (índice {coluna}).")
        except Exception as e:
            # Se houver erro na leitura ou conversão, usa a coluna padrão
            coluna = 2
            logger.warning(f"Erro ao ler {arquivo_coluna}. Usando coluna padrão: 3 (índice {coluna}).", exc_info=True)
    
    # Atualizar apenas o arquivo de configuração em memória, não no coluna.txt
    config["coluna_selecionada"] = coluna
    try:
        with open("caminho_planilha.json", "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        logger.info("Arquivo de configuração atualizado com a coluna selecionada.")
    except Exception as e:
        logger.error("Erro ao atualizar o arquivo de configuração.", exc_info=True)
    
    # Adicionar um log para lembrar que não estamos atualizando coluna.txt
    logger.info(f"NOTA: A coluna atual ({coluna+1}) NÃO foi gravada no arquivo {arquivo_coluna}. Isso será feito por outra tarefa.")
    
    return coluna
